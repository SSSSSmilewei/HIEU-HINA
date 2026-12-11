> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

用户必须能够登录我们的应用，当用户登录后，他们的用户信息必须自动附加到他们创建的任何新笔记上。

我们现在将在后端实现对[基于令牌的认证](https://www.okta.com/identity-101/what-is-token-based-authentication/)的支持。

基于令牌的认证的原则在下面的顺序图中得到描述。

![sequence diagram of token-based authentication](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/16new.png)

- 用户通过使用React实现的登录表单开始登录

- 我们将在[第五章节](https://fullstackopen.com/en/part5)中把登录表单添加到前端。

- 这使得React代码将用户名和密码作为HTTP POST请求发送到服务器地址<i>/api/login</i>。

- 如果用户名和密码正确，服务器会生成一个<i>token</i>，以某种方式识别登录的用户。

- 令牌经过数字签名，使其不可能被伪造（用密码学手段）。

- 后端以一个状态代码响应，表明操作成功，并将令牌与响应一起返回。

- 浏览器保存令牌，例如保存到React应用的状态中。

- 当用户创建一个新的笔记（或做一些其他需要识别的操作），React代码将令牌与请求一起发送到服务器。

- 服务器使用该令牌来识别用户

让我们首先实现登录的功能。安装[jsonwebtoken](https://github.com/auth0/node-jsonwebtoken)库，它允许我们生成[JSON web tokens](https://jwt.io/)。

```bash
npm install jsonwebtoken
```

登录功能的代码在controllers/login.js文件中。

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

- 用户开始通过使用React实现的登录表单进行登录
    - 我们将在[第5部分](https://fullstackopen.com/en/part5)中将登录表单添加到前端
- 这会导致React代码将用户名和密码作为HTTP POST请求发送到服务器地址<i>/api/login</i>。
- 如果用户名和密码正确，服务器会生成一个以某种方式识别已登录用户的<i>token</i>。
    - 该token被数字签名，使其无法伪造（通过密码学手段）
- 后端以状态码响应，表示操作成功，并在响应中返回token。
- 浏览器保存token，例如保存到React应用的状态中。
- 当用户创建新的笔记（或进行其他需要身份验证的操作）时，React代码将请求一起将token发送到服务器。
- 服务器使用token来识别用户

代码首先通过请求中附带的<i>username</i>从数据库中搜索用户。

```js
const user = await User.findOne({ username })
```

接下来，它检查附加到请求的<i>password</i>。

```js
const passwordCorrect = user === null
  ? false
  : await bcrypt.compare(password, user.passwordHash)
```

因为密码本身并未保存到数据库，而是从密码计算出的<i>hashes</i>，所以使用_bcrypt.compare_方法来检查密码是否正确：

```js
await bcrypt.compare(password, user.passwordHash)
```

如果找不到用户，或者密码不正确，请求将以状态码[401 unauthorized](https://www.rfc-editor.org/rfc/rfc9110.html#name-401-unauthorized)进行响应。失败的原因在响应体中解释。

```js
if (!(user && passwordCorrect)) {
  return response.status(401).json({
    error: 'invalid username or password'
  })
}
```

如果密码正确，将使用方法 _jwt.sign_ 创建一个token。该 token 以数字签名的形式包含用户名和用户id。

```js
const userForToken = {
  username: user.username,
  id: user._id,
}

const token = jwt.sign(userForToken, process.env.SECRET)
```

该token已使用环境变量<i>SECRET</i>中的字符串作为<i>secret</i>进行数字签名。
数字签名确保只有知道秘密的方可以生成有效的token。
环境变量的值必须在<i>.env</i>文件中设置。

成功的请求将以状态码<i>200 OK</i>进行响应。生成的token和用户的用户名在响应体中返回。

```js
response
  .status(200)
  .send({ token, username: user.username, name: user.name })
```

现在只需要将登录代码添加到应用中，通过将新的路由器添加到<i>app.js</i>即可。

```js
const loginRouter = require('./controllers/login')

//...

app.use('/api/login', loginRouter)
```

让我们试试用 VS Code REST-client 登录。

![vscode rest post with username/password](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/17e.png)

它不工作。下面的内容被打印到控制台。

```bash
(node:32911) UnhandledPromiseRejectionWarning: Error: secretOrPrivateKey must have a value
    at Object.module.exports [as sign] (/Users/mluukkai/opetus/_2019fullstack-koodit/osa3/notes-backend/node_modules/jsonwebtoken/sign.js:101:20)
    at loginRouter.post (/Users/mluukkai/opetus/_2019fullstack-koodit/osa3/notes-backend/controllers/login.js:26:21)
(node:32911) UnhandledPromiseRejectionWarning: Unhandled promise rejection. This error originated either by throwing inside of an async function without a catch block, or by rejecting a promise which was not handled with .catch(). (rejection id: 2)
```

命令 _jwt.sign(userForToken, process.env.secret)_ 失败。我们忘记给环境变量<i>SECRET</i>设置一个值。它可以是任何字符串。当我们在文件<i>.env</i>中设置了这个值，登录就成功了。

一个成功的登录会返回用户的详细资料和令牌。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/18ea.png)

一个错误的用户名或密码会返回一个错误信息和正确的状态代码。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/19ea.png)

### Limiting creating new notes to logged in users

让我们更改创建新的笔记，使其只有在post请求附带有效token时才可能。然后，将笔记保存到由token识别的用户的笔记列表中。

将token从浏览器发送到服务器有几种方法。我们将使用[Authorization](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Headers/Authorization)头。该头还告诉我们使用了哪种[认证方案](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Authentication#Authentication_schemes)。如果服务器提供了多种认证方式，这可能是必要的。
识别方案告诉服务器应如何解释附加的凭据。

<i>Bearer</i> 方案适合我们的需求。

实际上，这意味着如果token是例如字符串 <i>eyJhbGciOiJIUzI1NiIsInR5c2VybmFtZSI6Im1sdXVra2FpIiwiaW</i> ，那么Authorization头将具有以下值：

```
Bearer eyJhbGciOiJIUzI1NiIsInR5c2VybmFtZSI6Im1sdXVra2FpIiwiaW
```

创建新的笔记将如此改变（<i>controllers/notes.js</i>）：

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

  const note = new Note({
    content: body.content,
    important: body.important === undefined ? false : body.important,
    user: user._id
  })

  const savedNote = await note.save()
  user.notes = user.notes.concat(savedNote._id)
  await user.save()

  response.json(savedNote)
})
```

辅助函数_getTokenFrom_将token从<i>authorization</i>头部分离出来。使用_jwt.verify_检查token的有效性。该方法还解码token，或返回token基于的对象。

```js
const decodedToken = jwt.verify(token, process.env.SECRET)
```

如果token丢失或无效，将引发异常<i>JsonWebTokenError</i>。我们需要扩展错误处理中间件以处理这种特殊情况：

```js
const errorHandler = (error, request, response, next) => {
  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } else if (error.name === 'ValidationError') {
    return response.status(400).json({ error: error.message })
  } else if (error.name === 'MongoServerError' && error.message.includes('E11000 duplicate key error')) {
    return response.status(400).json({ error: 'expected `username` to be unique' })
  } else if (error.name ===  'JsonWebTokenError') { // highlight-line
    return response.status(400).json({ error: 'token missing or invalid' }) // highlight-line
  }

  next(error)
}
```

从token解码的对象包含<i>username</i>和<i>id</i>字段，这些字段告诉服务器是谁发出的请求。

如果从token解码的对象不包含用户的身份（_decodedToken.id_未定义），则返回错误状态码[401 unauthorized](https://www.rfc-editor.org/rfc/rfc9110.html#name-401-unauthorized)，并在响应体中解释失败的原因。

```js
if (!decodedToken.id) {
  return response.status(401).json({
    error: 'token invalid'
  })
}
```

当请求者的身份被解析后，执行将像以前一样继续。

现在，如果<i>authorization</i>头给出了正确的值，即字符串<i>Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ</i>，其中第二个值是<i>login</i>操作返回的token，那么就可以使用Postman创建新的笔记了。

在Postman中，这看起来如下：

![postman添加bearer token](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/20new.png)

和在Visual Studio Code REST客户端中

![vscode添加bearer token示例](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/21new.png)

当前应用程序代码可以在[GitHub](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-9)上找到，分支是<i>part4-9</i>。

如果应用程序有多个接口需要身份验证，JWT的验证应该分离到自己的中间件中。也可以使用现有的库，如[express-jwt](https://www.npmjs.com/package/express-jwt)。

### Problems of Token-based authentication

Token认证是很容易实现的，但它包含一个问题。一旦API用户，例如React应用得到一个令牌，API就会对令牌持有者产生盲目信任。如果令牌持有者的访问权被撤销了怎么办？

这个问题有两种解决方案。比较简单的是限制令牌的有效期。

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

令牌过期后，客户端应用需要获取新令牌。通常，这是通过强制用户重新登录应用程序来实现的。

应扩展错误处理中间件，以便在令牌过期的情况下给出适当的错误：

```js
const errorHandler = (error, request, response, next) => {
  logger.error(error.message)

  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } else if (error.name === 'ValidationError') {
    return response.status(400).json({ error: error.message })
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

过期时间越短，解决方案就越安全。所以如果令牌落入坏人之手，或者用户对系统的访问需要被撤销，令牌只能在有限的时间内使用。另一方面，过期时间短会给用户带来潜在的痛苦，用户必须更频繁地登录系统。

另一个解决方案是将每个令牌的信息保存在后端数据库中，并为每个API请求检查该令牌对应的访问权是否仍然有效。通过这种方案，访问权可以在任何时候被撤销。这种方案通常被称为<i>服务器端会话</i>。

服务器端会话的消极方面是增加了后端的复杂性，也影响了性能，因为需要对每个API请求到数据库的token有效性进行检查数据库访问相比检查token本身的有效性要慢得多。这就是为什么将一个token对应的会话保存到一个<i>键-值数据库</i>（如[Redis](https://redis.io/)）是很常见的，与MongoDB或关系型数据库相比，其功能有限，但在某些使用场景下速度极快。

当使用服务器端会话时，令牌通常只是一个随机字符串，不包括关于用户的任何信息，因为在使用jwt令牌时通常是这样的。对于每个API请求，服务器从数据库中获取有关用户身份的相关信息。另外，通常不使用授权头，而是使用<i>cookies</i>作为客户端和服务器之间传输令牌的机制。

### End notes

代码有很多变化，这对一个快节奏的软件项目来说，造成了一个典型的问题：大多数测试都坏了。由于课程的这一部分已经充斥着新信息，我们将把修复测试留作一个非强制性的练习。

使用token认证的用户名、密码和应用程序必须始终通过[HTTPS](https://en.wikipedia.org/wiki/HTTPS)使用。我们可以在我们的应用程序中使用Node [HTTPS](https://nodejs.org/docs/latest-v18.x/api/https.html)服务器（它需要更多的配置），而不是[HTTP](https://nodejs.org/docs/latest-v18.x/api/http.html)服务器。另一方面，我们应用程序的生产版本在Fly.io上，所以我们的应用程序保持安全：Fly.io将浏览器和Fly.io服务器之间的所有流量通过HTTPS路由。

我们将在[下一部分](https://fullstackopen.com/en/part5)中实现对前端的登录。

**注意：**在这个阶段，在部署的笔记应用中，预计创建笔记的功能将停止工作，因为后端登录功能尚未与前端链接。

<div class="tasks">

### Exercises 4.15.-4.23.

在接下来的练习中，将为Bloglist应用实现用户管理的基础知识。最安全的方法是从第四章节的[用户管理](https://fullstackopen.com/en/part4/user_administration)到[基于令牌的认证](https://fullstackopen.com/en/part4/token_authentication)这一章的故事。当然，你也可以发挥你的创造力。

**还有一个警告：**如果你注意到你在混合使用async/await和_then_调用，那么99%肯定是你做错了什么。使用其中之一，而不是同时使用。

#### 4.15: Blog List Expansion, step3

实现一种创建新用户的方法，通过HTTP POST-request来解决<i>api/users</i>。用户有<i>用户名、密码和姓名</i>。

不要将密码以明文形式保存到数据库中，而是使用<i>bcrypt</i>库，就像我们在第四章节[创建新用户](https://fullstackopen.com/en/part4/user_administration#creating-users)中所做的那样。

**NB** 一些Windows用户在使用<i>bcrypt</i>时遇到问题。如果你遇到问题，请用命令删除该库

```bash
npm uninstall bcrypt
```

并安装 [bcryptjs](https://www.npmjs.com/package/bcryptjs) 来代替。

实现一种方法，通过做一个合适的HTTP请求来查看所有用户的详细信息。

例如，用户列表可以如下所示。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/22.png)

#### 4.16*: Blog List Expansion, step4

添加一个功能，在创建新用户时增加以下限制。必须给出用户名和密码。用户名和密码都必须至少有3个字符长。用户名必须是唯一的。

如果创建了无效的用户，该操作必须以一个合适的状态代码和某种错误信息来回应。

**NB** 不要用Mongoose验证来测试密码限制。这不是一个好主意，因为后端收到的密码和保存在数据库中的密码哈希值不是一回事。在使用Mongoose验证之前，应该像我们在[第3章节](https://fullstackopen.com/en/part3/node_js_and_express)中那样在控制器中验证密码长度。

同时，实施测试，检查无效的用户是否被创建，无效的添加用户操作是否返回合适的状态代码和错误信息。

#### 4.17: Blog List Expansion, step5

扩展博客，使每个博客包含博客创建者的信息。

修改添加新的博客，以便当一个新的博客被创建时，数据库中的任何<i></i>用户都被指定为它的创建者（例如，首先找到的那个）。根据第4章节章节[populate](https://fullstackopen.com/en/part4/user_administration#populate)来实现。

哪个用户被指定为创建者还不重要。该功能在练习4.19中完成。

修改列出所有博客，使创建者的用户信息与博客一起显示。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/23e.png)

列出所有用户，同时显示每个用户创建的博客。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/24e.png)

#### 4.18: Blog List Expansion, step6

根据第四章节[令牌认证](https://fullstackopen.com/en/part4/token_authentication)实施基于令牌的认证。

#### 4.19: Blog List Expansion, step7

修改添加新的博客，以便只有在HTTP POST请求中发送了有效的令牌才有可能。由令牌识别的用户被指定为博客的创建者。

#### 4.20*: Blog List Expansion, step8

[这个例子](https://fullstackopen.com/en/part4/token_authentication)来自第四章节，显示了用_getTokenFrom_辅助函数从头文件中获取令牌。

如果你使用了相同的解决方案，请将获取令牌重构为一个[中间件](https://fullstackopen.com/en/part3/node_js_and_express#middleware)。中间件应该从<i>Authorization</i>头中获取令牌，并将其放到<i>request</i>对象的<i>token</i>字段中。

换句话说，如果你在所有路由之前的<i>app.js</i>文件中注册了这个中间件

```js
app.use(middleware.tokenExtractor)
```

路由可以用_request.token_来访问令牌。
```js
blogsRouter.post('/', async (request, response) => {
  // ..
  const decodedToken = jwt.verify(request.token, process.env.SECRET)
  // ..
})
```

记住，一个正常的[中间件](https://fullstackopen.com/en/part3/node_js_and_express#middleware)是一个有三个参数的函数，在最后调用最后一个参数<i>next</i>，以便将控制权转移到下一个中间件。

```js
const tokenExtractor = (request, response, next) => {
  // code that extracts the token

  next()
}
```

#### 4.21*: Blog List Expansion, step9

改变删除博客的操作，使一个博客只能由添加该博客的用户删除。因此，只有当与请求一起发送的令牌与博客创建者的令牌相同时，删除博客才有可能。

如果尝试删除一个博客，但没有令牌或由错误的用户删除，该操作应返回一个合适的状态代码。

注意，如果你从数据库中获取一个博客。

```js
const blog = await Blog.findById(...)
```

字段<i>blog.user</i>并不包含一个字符串，而是一个对象。因此，如果你想比较从数据库中获取的对象的id和一个字符串id，正常的比较操作是不起作用的。从数据库中获取的id必须先被解析成一个字符串。

```js
if ( blog.user.toString() === userid.toString() ) ...
```

#### 4.22*:  Blog List Expansion, step10

新博客的创建和博客的删除都需要找出进行操作的用户的身份。我们在练习4.20中所做的中间件_tokenExtractor_有帮助，但<i>post</i>和<i>delete</i>操作的处理程序仍然需要找出谁是持有特定令牌的用户。

现在创建一个新的中间件_userExtractor_，它可以找出用户并将其设置为请求对象。当你在<i>app.js</i>中注册这个中间件时

```js
app.use(middleware.userExtractor)
```

用户将被设置在_request.user_字段中。

```js
blogsRouter.post('/', async (request, response) => {
  // get user from request object
  const user = request.user
  // ..
})

blogsRouter.delete('/:id', async (request, response) => {
  // get user from request object
  const user = request.user
  // ..
})
```

注意，有可能只为一组特定的路由注册一个中间件。因此，与其在所有的路由中使用_userExtractor_，不如在所有的路由中使用_userExtractor_。

```js
// use the middleware in all routes
app.use(userExtractor) // highlight-line

app.use('/api/blogs', blogsRouter)
app.use('/api/users', usersRouter)
app.use('/api/login', loginRouter)
```

我们可以把它注册为只在<i>/api/blogs</i>路径下执行。

```js
// use the middleware only in /api/blogs routes
app.use('/api/blogs', userExtractor, blogsRouter) // highlight-line
app.use('/api/users', usersRouter)
app.use('/api/login', loginRouter)
```

正如我们所看到的，这可以通过连锁多个中间件作为函数<i>use</i>的参数来实现。也可以只为一个特定的操作注册一个中间件。

```js
router.post('/', userExtractor, async (request, response) => {
  // ...
}
```

#### 4.23*:  Blog List Expansion, step11

在添加了基于令牌的认证后，添加一个新博客的测试出现了问题。修复测试。同时写一个新的测试，以确保在没有提供令牌的情况下，添加一个博客会以适当的状态代码<i>401 Unauthorized</i>失败。

[这个](https://github.com/visionmedia/supertest/issues/398)在做修复时很可能有用。

这是这部分课程的最后一个练习，是时候把你的代码推送到GitHub，并把你所有完成的练习标记到[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)。

</div>
