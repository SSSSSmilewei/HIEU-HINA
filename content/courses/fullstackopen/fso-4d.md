> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

用户必须能够登录我们的应用；用户登录后，其用户信息必须自动附加到他创建的任何新笔记上。

现在我们要在后端实现[基于令牌的身份认证（token-based authentication）](https://www.okta.com/identity-101/what-is-token-based-authentication/)。

基于 token 的身份认证原理如下面的时序图所示：

![基于 token 的身份认证时序图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/16new.png)

- 用户首先通过用 React 实现的登录表单登录
    - 我们会在[第 5 部分](https://fullstackopen.com/en/part5)把登录表单加到前端
- 这使得 React 代码以 HTTP POST 请求把用户名和密码发送到服务器地址 <i>/api/login</i>。
- 如果用户名和密码正确，服务器生成一个能以某种方式识别已登录用户的 <i>token</i>。
    - token 经过数字签名，因此无法伪造（靠密码学手段保证）
- 后端以表示操作成功的状态码作出响应，并随响应返回 token。
- 浏览器保存这个 token，例如保存到 React 应用的 state 中。
- 当用户创建新笔记（或做其他需要识别身份的操作）时，React 代码把 token 随请求一起发给服务器。
- 服务器用 token 识别用户

先来实现登录功能。安装 [jsonwebtoken](https://github.com/auth0/node-jsonwebtoken) 库，它可以用来生成 [JSON web token](https://jwt.io/)。

```bash
npm install jsonwebtoken
```

登录功能的代码放在 <i>controllers/login.js</i> 文件中。

```js
const jwt = require('jsonwebtoken')
const bcrypt = require('bcrypt')
const loginRouter = require('express').Router()
const User = require('../models/user')

loginRouter.post('/', async (request, response) => {
  const { username, password } = request.body

  const user = await User.findOne({ username })
  const passwordCorrect = user === null
    ? false
    : await bcrypt.compare(password, user.passwordHash)

  if (!(user && passwordCorrect)) {
    return response.status(401).json({
      error: 'invalid username or password'
    })
  }

  const userForToken = {
    username: user.username,
    id: user._id,
  }

  const token = jwt.sign(userForToken, process.env.SECRET)

  response
    .status(200)
    .send({ token, username: user.username, name: user.name })
})

module.exports = loginRouter
```

代码首先根据请求中附带的 <i>username</i> 在数据库里查找用户。

```js
const user = await User.findOne({ username })
```

接着检查同样附在请求中的 <i>password</i>。

```js
const passwordCorrect = user === null
  ? false
  : await bcrypt.compare(password, user.passwordHash)
```

数据库中保存的不是密码本身，而是由密码计算出的<i>哈希值</i>，所以用 _bcrypt.compare_ 方法检查密码是否正确：

```js
await bcrypt.compare(password, user.passwordHash)
```

如果找不到用户，或密码不正确，请求会以状态码 [401 unauthorized](https://www.rfc-editor.org/rfc/rfc9110.html#name-401-unauthorized) 响应，失败原因写在响应体中。

```js
if (!(user && passwordCorrect)) {
  return response.status(401).json({
    error: 'invalid username or password'
  })
}
```

如果密码正确，就用 _jwt.sign_ 方法创建一个 token。token 中以数字签名的形式包含了用户名和用户 id。

```js
const userForToken = {
  username: user.username,
  id: user._id,
}

const token = jwt.sign(userForToken, process.env.SECRET)
```

token 是用环境变量 <i>SECRET</i> 中的一个字符串作为<i>密钥（secret）</i>进行数字签名的。
数字签名保证了只有知道密钥的一方才能生成有效的 token。
这个环境变量的值必须在 <i>.env</i> 文件中设置。

请求成功时以状态码 <i>200 OK</i> 响应，生成的 token 和用户名放在响应体中返回。

```js
response
  .status(200)
  .send({ token, username: user.username, name: user.name })
```

现在只需把新的路由添加到 <i>app.js</i>，登录代码就加进应用了。

```js
const loginRouter = require('./controllers/login')

//...

app.use('/api/login', loginRouter)
```

用 VS Code REST-client 试着登录：

![用 vscode rest 发送带用户名和密码的 post 请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/17e.png)

行不通。控制台打印出如下内容：

```bash
(node:32911) UnhandledPromiseRejectionWarning: Error: secretOrPrivateKey must have a value
    at Object.module.exports [as sign] (/Users/mluukkai/opetus/_2019fullstack-koodit/osa3/notes-backend/node_modules/jsonwebtoken/sign.js:101:20)
    at loginRouter.post (/Users/mluukkai/opetus/_2019fullstack-koodit/osa3/notes-backend/controllers/login.js:26:21)
(node:32911) UnhandledPromiseRejectionWarning: Unhandled promise rejection. This error originated either by throwing inside of an async function without a catch block, or by rejecting a promise which was not handled with .catch(). (rejection id: 2)
```

_jwt.sign(userForToken, process.env.SECRET)_ 这条命令失败了：我们忘了给环境变量 <i>SECRET</i> 赋值。它可以是任意字符串。在 <i>.env</i> 文件里设好值（并重启服务器）后，登录就能用了。

登录成功会返回用户信息和 token：

![vs code rest 响应显示用户信息和 token](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/18ea.png)

用户名或密码错误时，返回错误信息和相应的状态码：

![vs code rest 对错误登录信息的响应](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/19ea.png)

### 限制只有登录用户能创建笔记

我们来修改创建笔记的功能：只有 post 请求带有有效 token 时才能创建。笔记会保存到 token 所标识用户的笔记列表中。

从浏览器向服务器发送 token 有几种方式。我们使用 [Authorization](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Authorization) 请求头。这个请求头还指明了所用的[认证方案（authentication scheme）](https://developer.mozilla.org/en-US/docs/Web/HTTP/Authentication#Authentication_schemes)。当服务器提供多种认证方式时，这一点可能是必要的。
指明方案，就是告诉服务器应当如何解读附带的凭据。

<i>Bearer</i> 方案适合我们的需求。

实际上，这意味着如果 token 是字符串 <i>eyJhbGciOiJIUzI1NiIsInR5c2VybmFtZSI6Im1sdXVra2FpIiwiaW</i>，那么 Authorization 请求头的值就是：

```
Bearer eyJhbGciOiJIUzI1NiIsInR5c2VybmFtZSI6Im1sdXVra2FpIiwiaW
```

创建新笔记的代码改成这样（<i>controllers/notes.js</i>）：

```js
const jwt = require('jsonwebtoken') //highlight-line

// ...
  //highlight-start
const getTokenFrom = request => {
  const authorization = request.get('authorization')
  if (authorization && authorization.startsWith('Bearer ')) {
    return authorization.replace('Bearer ', '')
  }
  return null
}
  //highlight-end

notesRouter.post('/', async (request, response) => {
  const body = request.body
//highlight-start
  const decodedToken = jwt.verify(getTokenFrom(request), process.env.SECRET)
  if (!decodedToken.id) {
    return response.status(401).json({ error: 'token invalid' })
  }

  const user = await User.findById(decodedToken.id)
//highlight-end

  if (!user) {
    return response.status(400).json({ error: 'UserId missing or not valid' })
  }

  const note = new Note({
    content: body.content,
    important: body.important || false,
    user: user._id
  })

  const savedNote = await note.save()
  user.notes = user.notes.concat(savedNote._id)
  await user.save()

  response.status(201).json(savedNote)
})
```

辅助函数 _getTokenFrom_ 从 <i>authorization</i> 请求头中分离出 token。token 的有效性用 _jwt.verify_ 检查。这个方法同时会解码 token，也就是返回当初生成 token 所依据的那个对象。

```js
const decodedToken = jwt.verify(token, process.env.SECRET)
```

如果 token 缺失或无效，会抛出 <i>JsonWebTokenError</i> 异常。需要扩展错误处理中间件来处理这种情况：

```js
const errorHandler = (error, request, response, next) => {
  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } else if (error.name === 'ValidationError') {
    return response.status(400).json({ error: error.message })
  } else if (error.name === 'MongoServerError' && error.message.includes('E11000 duplicate key error')) {
    return response.status(400).json({ error: 'expected `username` to be unique' })
  } else if (error.name ===  'JsonWebTokenError') { // highlight-line
    return response.status(401).json({ error: 'token invalid' }) // highlight-line
  }

  next(error)
}
```

从 token 解码出的对象包含 <i>username</i> 和 <i>id</i> 字段，告诉服务器是谁发的请求。

如果从 token 解码出的对象不包含用户身份（_decodedToken.id_ 是 undefined），就返回错误状态码 [401 unauthorized](https://www.rfc-editor.org/rfc/rfc9110.html#name-401-unauthorized)，并在响应体中说明失败原因。

```js
if (!decodedToken.id) {
  return response.status(401).json({
    error: 'token invalid'
  })
}
```

确定了请求者的身份之后，执行流程和之前一样。

现在用 Postman 就可以创建新笔记了，前提是给 <i>authorization</i> 请求头设置正确的值，即字符串 <i>Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ</i>，其中第二部分是 <i>login</i> 操作返回的 token。

用 Postman 操作如下所示：

![在 postman 中添加 bearer token](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/20new.png)

用 Visual Studio Code REST client 则是这样

![在 vscode 中添加 bearer token 的示例](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/21new.png)

当前应用代码可以在 [GitHub](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-9) 的 <i>part4-9</i> 分支中找到。

如果应用有多个需要识别身份的接口，应当把 JWT 校验单独抽成一个中间件。也可以用现成的库，比如 [express-jwt](https://www.npmjs.com/package/express-jwt)。

### 基于 token 的身份认证的问题

token 认证实现起来很容易，但有一个问题。一旦 API 的使用者（例如一个 React 应用）拿到了 token，API 就无条件信任持有者。如果需要撤销 token 持有者的访问权限怎么办？

这个问题有两种解决办法。比较简单的一种是限制 token 的有效期：

```js
loginRouter.post('/', async (request, response) => {
  const { username, password } = request.body

  const user = await User.findOne({ username })
  const passwordCorrect = user === null
    ? false
    : await bcrypt.compare(password, user.passwordHash)

  if (!(user && passwordCorrect)) {
    return response.status(401).json({
      error: 'invalid username or password'
    })
  }

  const userForToken = {
    username: user.username,
    id: user._id,
  }

  // token expires in 60*60 seconds, that is, in one hour
  // highlight-start
  const token = jwt.sign(
    userForToken, 
    process.env.SECRET,
    { expiresIn: 60*60 }
  )
  // highlight-end

  response
    .status(200)
    .send({ token, username: user.username, name: user.name })
})
```

token 过期后，客户端应用需要获取新的 token，通常的做法是强制用户重新登录。

应当扩展错误处理中间件，让 token 过期时返回恰当的错误：

```js
const errorHandler = (error, request, response, next) => {
  logger.error(error.message)

  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } else if (error.name === 'ValidationError') {
    return response.status(400).json({ error: error.message })
  } else if (error.name === 'MongoServerError' && error.message.includes('E11000 duplicate key error')) {
    return response.status(400).json({
      error: 'expected `username` to be unique'
    })
  } else if (error.name === 'JsonWebTokenError') {
    return response.status(401).json({
      error: 'invalid token'
    })
  // highlight-start  
  } else if (error.name === 'TokenExpiredError') {
    return response.status(401).json({
      error: 'token expired'
    })
  }
  // highlight-end

  next(error)
}
```

过期时间越短，方案越安全。即使 token 落入他人之手，或需要撤销某用户对系统的访问权，token 也只能在有限的时间内使用。不过，过期时间太短可能让用户难受，因为需要更频繁地登录。

另一种办法是把每个 token 的信息保存到后端数据库，对每个 API 请求检查 token 对应的访问权限是否仍然有效。这样就可以随时撤销访问权限。这类方案常被称为<i>服务器端会话（server-side session）</i>。

服务器端会话的缺点是增加了后端的复杂度，还影响性能，因为每个 API 请求都要到数据库里检查 token 是否有效。比起检查 token 本身的有效性，访问数据库慢得多。所以很常见的做法是把 token 对应的会话保存在<i>键值数据库</i>中，例如 [Redis](https://redis.io/)。它的功能比 MongoDB 或关系型数据库之类有限，但在某些使用场景下极快。

使用服务器端会话时，token 往往只是一个随机字符串，不像 jwt token 那样通常包含用户信息。每个 API 请求到来时，服务器从数据库中取出与用户身份相关的信息。另外，也常常不用 Authorization 请求头，而是用 <i>cookie</i> 作为在客户端和服务器之间传递 token 的机制。

### 结束语

代码改动很多，带来了快节奏软件项目的一个典型问题：大部分测试都坏掉了。由于课程的这一部分已经塞满了新知识，修复测试就留作一道非必做练习。

用户名、密码和使用 token 认证的应用，必须始终通过 [HTTPS](https://en.wikipedia.org/wiki/HTTPS) 使用。我们可以在应用中用 Node 的 [HTTPS](https://nodejs.org/docs/latest-v18.x/api/https.html) 服务器代替 [HTTP](https://nodejs.org/docs/latest-v18.x/api/http.html) 服务器（需要更多配置）。另一方面，应用的生产版本部署在 Fly.io 上，所以仍然是安全的：浏览器与 Fly.io 服务器之间的所有流量，Fly.io 都通过 HTTPS 转发。

我们将在[下一部分](https://fullstackopen.com/en/part5)实现前端的登录。

<div class="tasks">

### 练习 4.15.-4.23.

接下来的练习要为 Bloglist 应用实现用户管理的基础功能。最稳妥的做法是按教材从第 4 部分的[用户管理](https://fullstackopen.com/en/part4/user_administration)一章学到[token 认证](https://fullstackopen.com/en/part4/token_authentication)一章。当然，你也可以发挥自己的创造力。

**再警告一次：**如果你发现自己在混用 async/await 和 _then_ 调用，99% 可以肯定哪里做错了。二选一，绝不要两个都用。

#### 4.15：博客列表扩展，第 3 步

实现通过向地址 <i>api/users</i> 发送 HTTP POST 请求来创建新用户。用户有 <i>username、password 和 name</i>。

不要把密码以明文保存到数据库，而是像第 4 部分[创建用户](https://fullstackopen.com/en/part4/user_administration#creating-users)一章那样使用 <i>bcrypt</i> 库。

**注意**：一些 Windows 用户在使用 <i>bcrypt</i> 时遇到过问题。如果你也遇到了，用下面的命令移除这个库

```bash
npm uninstall bcrypt 
```

然后改为安装 [bcryptjs](https://www.npmjs.com/package/bcryptjs)。

实现通过恰当的 HTTP 请求查看所有用户的详细信息。

用户列表可以是下面这个样子：

![浏览器访问 api/users 显示两个用户的 JSON 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/22.png)

#### 4.16*：博客列表扩展，第 4 步

添加一项功能，给创建新用户加上如下限制：用户名和密码都必须提供，且长度都至少为 3 个字符；用户名必须唯一。

如果试图创建无效的用户，操作必须以合适的状态码和某种错误信息作出响应。

**注意**：不要用 Mongoose 的验证来检查密码限制。这样做并不好，因为后端收到的密码和保存到数据库的密码哈希不是同一个东西。密码长度应当像[第 3 部分](https://fullstackopen.com/en/part3/validation_and_es_lint)那样，在使用 Mongoose 验证之前在控制器里校验。

另外，**编写测试**，确保无效的用户不会被创建，并且无效的添加用户操作会返回合适的状态码和错误信息。

**注意**：如果你打算把测试写在多个文件里，需要知道默认情况下每个测试文件在自己的进程中执行（见[文档](https://nodejs.org/api/test.html#test-runner-execution-model)中的 _Test execution model_）。结果是不同的测试文件会同时执行。由于各测试共用同一个数据库，同时执行可能出问题。可以带上选项 _--test-concurrency=1_ 执行测试（即让它们串行执行）来避免。

#### 4.17：博客列表扩展，第 5 步

扩展博客，让每篇博客都包含创建者的信息。

修改添加博客的功能：创建新博客时，指定数据库中的<i>任意</i>一个用户作为创建者（例如查到的第一个）。按第 4 部分的 [populate](https://fullstackopen.com/en/part4/user_administration#populate) 一章来实现。
现在指定哪个用户做创建者无关紧要，这个功能会在练习 4.19 中完成。

修改列出所有博客的功能，让每篇博客同时显示创建者的用户信息：

![api/blogs 的 JSON 数据中内嵌了创建者的用户信息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/23e.png)

列出所有用户时也显示每个用户创建的博客：

![api/users 的 JSON 数据中内嵌了博客](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/24e.png)

#### 4.18：博客列表扩展，第 6 步

按第 4 部分的 [token 认证](https://fullstackopen.com/en/part4/token_authentication)一章实现基于 token 的身份认证。

#### 4.19：博客列表扩展，第 7 步

修改添加博客的功能：只有 HTTP POST 请求带有有效 token 时才能添加。token 所标识的用户被指定为博客的创建者。

#### 4.20*：博客列表扩展，第 8 步

第 4 部分的[这个示例](https://fullstackopen.com/en/part4/token_authentication#limiting-creating-new-notes-to-logged-in-users)展示了在 <i>controllers/blogs.js</i> 中用辅助函数 _getTokenFrom_ 从请求头取出 token。

如果你用了同样的做法，请把取 token 的逻辑重构成一个[中间件](https://fullstackopen.com/en/part3/node_js_and_express#middleware)。该中间件应当从 <i>Authorization</i> 请求头取出 token，赋给 <i>request</i> 对象的 <i>token</i> 字段。

换句话说，如果你在 <i>app.js</i> 文件中把这个中间件注册在所有路由之前

```js
app.use(middleware.tokenExtractor)
```

路由就可以用 _request.token_ 访问 token：

```js
blogsRouter.post('/', async (request, response) => {
  // ..
  const decodedToken = jwt.verify(request.token, process.env.SECRET)
  // ..
})
```

记住，普通的[中间件函数](https://fullstackopen.com/en/part3/node_js_and_express#middleware)是一个有三个参数的函数，最后要调用末尾那个参数 <i>next</i>，把控制权交给下一个中间件：

```js
const tokenExtractor = (request, response, next) => {
  // code that extracts the token

  next()
}
```

#### 4.21*：博客列表扩展，第 9 步

修改删除博客的操作：只有添加该博客的用户才能删除它。也就是说，只有请求携带的 token 与博客创建者的 token 一致时，才能删除博客。

如果不带 token 或由无效用户尝试删除博客，操作应当返回合适的状态码。

注意，如果你从数据库中取出一篇博客，

```js
const blog = await Blog.findById(...)
```

字段 <i>blog.user</i> 里装的不是字符串，而是一个对象。所以要比较从数据库取出的对象 ID 和字符串 ID 时，普通的比较运算不管用。必须先把从数据库取出的 ID 转成字符串。

```js
if ( blog.user.toString() === userid.toString() ) ...
```

#### 4.22*：博客列表扩展，第 10 步

创建博客和删除博客都需要弄清是哪个用户在操作。练习 4.20 中做的中间件 _tokenExtractor_ 有帮助，但 <i>post</i> 和 <i>delete</i> 两个处理函数仍然需要查出持有某个 token 的用户是谁。

现在新建一个名为 userExtractor 的中间件，识别与请求相关的用户，并把它附加到请求对象上。注册中间件后，post 和 delete 处理函数应当能直接通过 request.user 访问用户：

```js
blogsRouter.post('/', userExtractor, async (request, response) => {
  // get user from request object
  const user = request.user
  // ..
})

blogsRouter.delete('/:id', userExtractor, async (request, response) => {
  // get user from request object
  const user = request.user
  // ..
})
```

注意，这里 userExtractor 中间件是注册在单个路由上的，所以只在特定情况下执行。因此，与其让所有路由都使用 _userExtractor_，

```js
// use the middleware in all routes
app.use(middleware.userExtractor) // highlight-line

app.use('/api/blogs', blogsRouter)  
app.use('/api/users', usersRouter)
app.use('/api/login', loginRouter)
```

不如把它注册为只对路径 <i>/api/blogs</i> 的路由执行：

```js
// use the middleware only in /api/blogs routes
app.use('/api/blogs', middleware.userExtractor, blogsRouter) // highlight-line
app.use('/api/users', usersRouter)
app.use('/api/login', loginRouter)
```

做法是把多个中间件函数作为 <i>use</i> 函数的参数串起来。同样，中间件也可以只注册到单个路由上：

```js
router.post('/', userExtractor, async (request, response) => {
  // ...
})
```

确保不带 token 用 GET 请求获取所有博客仍然可行。

#### 4.23*：博客列表扩展，第 11 步

加上基于 token 的身份认证后，添加博客的测试坏掉了。修好它们。另外写一个新测试，确保在没有提供 token 时，添加博客会以恰当的状态码 <i>401 Unauthorized</i> 失败。

修复时，[这个](https://github.com/visionmedia/supertest/issues/398)很可能用得上。

这是课程本部分的最后一个练习。现在把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记你完成的所有练习。

</div>
