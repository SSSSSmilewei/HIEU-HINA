> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

上一节我们用了两个不同的基础镜像：ubuntu 和 node，并做了一些手工操作，让一个简单的「Hello, World!」跑了起来。过程中学到的工具和命令会很有用。本节我们将学习如何构建镜像、如何为应用配置环境。我们从一个普通的 Express/Node.js 后端开始，再在它之上接入其他服务，包括 MongoDB 数据库。

### Dockerfile

与其靠往容器里复制文件来修改容器，不如创建一个包含「Hello, World!」应用的新镜像。做这件事的工具就是 Dockerfile。Dockerfile 是一个简单的文本文件，里面写着创建镜像的全部指令。我们以「Hello, World!」应用为例，创建一个示例 Dockerfile。

如果还没有，请在你的机器上建一个目录，在里面创建名为 <i>Dockerfile</i> 的文件。再在 Dockerfile 旁边放一个 <i>index.js</i>，内容是 _console.log('Hello, World!')_。目录结构应该是这样的：

```
├── index.js
└── Dockerfile
```

在这个 Dockerfile 里，我们要告诉镜像三件事：

- 以 node:16 作为我们镜像的基础
- 把 index.js 放进镜像里，这样就不必手动复制到容器中
- 用这个镜像运行容器时，用 Node 执行 index.js 文件。

把上述要求写出来，就是一个基本的 Dockerfile。这个文件通常最好放在项目根目录。

写好的 <i>Dockerfile</i> 如下：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY ./index.js ./index.js

CMD node index.js
```

FROM 指令告诉 Docker，镜像的基础是 node:16。COPY 指令把宿主机上的 <i>index.js</i> 文件复制到镜像中的同名文件。CMD 指令说明执行 _docker run_ 时做什么。CMD 是默认命令，可以用写在镜像名后面的参数覆盖它。如果忘了用法，请看 _docker run --help_。

我们顺手加了一条 WORKDIR 指令，确保不会干扰镜像原有的内容。它保证后面的所有命令都以 <i>/usr/src/app</i> 作为工作目录。如果基础镜像里没有这个目录，会自动创建。

如果不指定 WORKDIR，就可能不小心覆盖重要文件。用 _docker run node:16 ls_ 查看 node:16 镜像的根目录（_/_），你会看到镜像里已经有的所有目录和文件。

现在可以用 _docker build_ 命令根据 Dockerfile 构建镜像了。我们给命令再加一个标志 _-t_，它可以为镜像命名：

```bash
$ docker build -t fs-hello-world . 
[+] Building 3.9s (8/8) FINISHED
...
```

所以结果就是「docker，请用这个目录里的 Dockerfile 构建一个标签为 fs-hello-world 的镜像」。你可以指向任意一个 Dockerfile，而在这里，一个简单的点表示<i>当前</i>目录中的 Dockerfile。这就是命令以点结尾的原因。构建完成后，用 _docker run fs-hello-world_ 运行它。

镜像只是文件，可以移动、下载和删除。用 _docker image ls_ 列出本地镜像，用 _docker image rm_ 删除它们。用 _docker image --help_ 查看还有哪些命令。

### 更有意义的镜像

把 Express 服务器放进容器，应该和把「Hello, World!」应用放进容器一样简单，唯一的区别是文件更多。好在 _COPY_ 指令可以处理这一切。我们删掉 index.js，创建一个新的 Express 服务器。用 [express-generator](https://expressjs.com/en/starter/generator.html) 生成一个基本的 Express 应用骨架。

```bash
$ npx express-generator
  ...
  
  install dependencies:
    $ npm install

  run the app:
    $ DEBUG=playground:* npm start
```

首先运行一下应用，看看我们刚刚创建了什么。注意，运行应用的命令可能和你的不一样，我的目录叫 playground。

```bash
$ npm install
$ DEBUG=playground:* npm start
  playground:server Listening on port 3000 +0ms
```

很好，现在可以访问 [http://localhost:3000](http://localhost:3000)，应用正在那里运行。

参照前面的例子，把它容器化应该比较容易。

- 以 node 作为基础镜像
- 设置工作目录，避免干扰基础镜像的内容
- 把当前目录中的所有文件复制到镜像里
- 用 DEBUG=playground:* npm start 启动

我们在项目根目录放入下面的 Dockerfile：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

CMD DEBUG=playground:* npm start
```

用命令 _docker build -t express-server ._ 根据 Dockerfile 构建镜像，再用 _docker run -p 3123:3000 express-server_ 运行。_-p_ 标志告诉 Docker：打开宿主机上的一个端口，并把它导向容器中的某个端口。格式是 _-p host-port:application-port_。

```bash
$ docker run -p 3123:3000 express-server

> playground@0.0.0 start
> node ./bin/www

Tue, 29 Jun 2021 10:55:10 GMT playground:server Listening on port 3000
```

> 如果你的应用没跑起来，请直接看下一节。那里解释了为什么即使按步骤正确操作也可能不成功。

应用现在运行起来了！向 [http://localhost:3123/](http://localhost:3123/) 发送一个 GET 请求测试一下。

目前关掉它很麻烦。请另开一个终端，用 _docker kill_ 命令杀掉应用。_docker kill_ 会向应用发送杀死信号（SIGKILL），强制它关闭。它需要容器的名称或 id 作为参数。

顺便一提，用 id 作参数时，只写 ID 的开头几位就足以让 Docker 知道指的是哪个容器。

```bash
$ docker container ls
  CONTAINER ID   IMAGE            COMMAND                  CREATED         STATUS         PORTS                                       NAMES
  48096ca3ffec   express-server   "docker-entrypoint.s…"   9 seconds ago   Up 6 seconds   0.0.0.0:3123->3000/tcp, :::3123->3000/tcp   infallible_booth

$ docker kill 48
  48
```

以后我们在 _-p_ 两边使用相同的端口，这样就不用记当初碰巧选了哪一个。

#### 修复复制粘贴带来的潜在问题

要写出更完善的 Dockerfile，还需要改几个步骤。由于我们跳过了一个重要步骤，上面的例子甚至可能并非在所有情况下都能运行。

在自己机器上运行 npm install 时，**Node 包管理器**（node package manager）在某些情况下会在安装步骤中安装特定于操作系统的依赖。用 COPY 指令时，我们可能无意中把在镜像里无法工作的部分也搬了进去。如果把 <i>node_modules</i> 目录复制进镜像，就很容易发生这种事。

构建镜像时务必牢记这一点。大部分操作（例如运行 _npm install_）最好在构建过程中<i>在容器内部</i>完成，而不是在构建之前做。简单的经验法则是：只复制那些你会推送到 GitHub 的文件。构建产物和依赖不应复制，因为它们可以在构建过程中安装。

我们可以用 <i>.dockerignore</i> 解决这个问题。.dockerignore 文件和 .gitignore 非常相似，可以用它阻止不需要的文件被复制进镜像。这个文件应该放在 Dockerfile 旁边。下面是一个 <i>.dockerignore</i> 可能的内容：

```
.dockerignore
.gitignore
node_modules
Dockerfile
```

不过在我们的场景中，只有 .dockerignore 还不够。我们需要在构建步骤中安装依赖。_Dockerfile_ 改为：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm install # highlight-line

CMD DEBUG=playground:* npm start
```

npm install 可能有风险。npm 提供了一个更适合安装依赖的工具，即 _ci_ 命令，用它代替 npm install。

ci 与 install 的区别：

- install 可能更新 package-lock.json
- 如果依赖的版本号带 ^ 或 ~，install 可能安装不同版本的依赖。

- ci 在安装任何东西之前会先删除 node_modules 文件夹
- ci 严格遵循 package-lock.json，不修改任何文件

简而言之：_ci_ 产生可靠的构建，而要安装新依赖时才用 _install_。

构建步骤中我们不安装任何新东西，也不希望版本突然发生变化，所以使用 _ci_：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci # highlight-line

CMD DEBUG=playground:* npm start
```

更好的做法是用 _npm ci --only=production_，不浪费时间安装开发依赖。

> 你在对比列表里应该注意到了：npm ci 会删除 node_modules 文件夹，所以有没有 .dockerignore 其实无所谓。不过，要优化构建过程时，.dockerignore 是个极好的工具。稍后我们会简单聊聊这些优化。

现在 Dockerfile 应该又能用了，运行 _docker build -t express-server . && docker run -p 3000:3000 express-server_ 试试。

> 注意，这里我们用 && 把两条 bash 命令串在一起。分别运行两条命令也能得到（几乎）相同的效果。用 && 串联命令时，如果其中一条失败，链中后面的命令就不会执行。

我们在 CMD 里为 npm start 设置了环境变量 _DEBUG=playground:*_。其实在 Dockerfile 中也可以用 ENV 指令设置环境变量。我们这样改：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci 

ENV DEBUG=playground:* # highlight-line

CMD npm start # highlight-line
```

> <i>如果你好奇 DEBUG 环境变量有什么用，请看[这里](http://expressjs.com/en/guide/debugging.html#debugging-express)。</i>

#### Dockerfile 最佳实践

创建镜像时应遵循两条经验法则：

- 尽量创建**安全**的镜像
- 尽量创建**小**的镜像

镜像越小，攻击面越小，也就越安全；小镜像在部署流水线中传输得也更快。

Snyk 整理了一份很好的清单，列出 Node/Express 容器化的 10 条最佳实践。请在[这里](https://snyk.io/blog/10-best-practices-to-containerize-nodejs-web-applications-with-docker/)阅读。

我们还留着一个很大的疏忽：应用以 root 身份运行，而不是使用权限较低的用户。最后再修一下 Dockerfile：

```Dockerfile
FROM node:16
  
WORKDIR /usr/src/app

COPY --chown=node:node . .  # highlight-line

RUN npm ci 

ENV DEBUG=playground:*
  
USER node # highlight-line

CMD npm start
```

<div class="tasks">

### 练习 12.5.

#### 练习 12.5：把一个 Node 应用容器化

你在第一个练习中克隆或复制的仓库里有一个 todo 应用。查看 todo-app/todo-backend 并通读其中的 README。暂时不用动 todo-frontend。

第 1 步：创建 <i>todo-app/todo-backend/Dockerfile</i> 并构建镜像，把 todo-backend 容器化。

第 2 步：运行 todo-backend 镜像，打开正确的端口。在浏览器中访问 http://localhost:3000/（如果你另行配置了端口，就用那个端口），确认访问计数器会增加。

提示：开始容器化之前，先在容器外运行应用，了解一下它。

</div>

### 使用 docker-compose

在上一节中，我们创建了 express-server，知道它运行在 3000 端口，并用 _docker build -t express-server . && docker run -p 3000:3000 express-server_ 运行它。这看起来已经是那种需要写进脚本才记得住的东西了。好在 Docker 为我们提供了更好的方案。

[Docker-compose](https://docs.docker.com/compose/) 是另一个很棒的工具，能帮助我们管理容器。随着对容器的了解逐渐加深，我们现在就开始使用 docker-compose，它能帮我们节省一些配置时间。

从这个链接安装 docker-compose 工具：[https://docs.docker.com/compose/install/](https://docs.docker.com/compose/install/)。

检查一下它能否正常工作：

```bash
$ docker-compose -v
docker-compose version 1.29.2, build 5becea4c
```

现在可以把刚才那条「咒语」变成一个 yaml 文件了。yaml 文件最大的好处是可以保存到 Git 仓库里！

在项目根目录、Dockerfile 旁边创建 **docker-compose.yml** 文件，内容如下：

```yaml
version: '3.8'            # Version 3.8 is quite new and should work

services:
  app:                    # The name of the service, can be anything
    image: express-server # Declares which image to use
    build: .              # Declares where to build if image is not found
    ports:                # Declares the ports to publish
      - 3000:3000
```

每一行的含义都以注释形式写明了。如果想看完整的规范，请参阅[文档](https://docs.docker.com/compose/compose-file/compose-file-v3/)。

现在可以用 _docker-compose up_ 构建并运行应用。如果想重新构建镜像，可以用 _docker-compose up --build_。

也可以用 _docker-compose up -d_ 在后台运行应用（_-d_ 表示 detached，即分离模式），用 _docker-compose down_ 关闭它。

像这样用文件<i>声明</i>你想要什么，而不是写一堆必须按特定顺序、特定次数运行的脚本，往往是很好的做法。

<div class="tasks">

### 练习 12.6.

#### 练习 12.6：docker-compose

创建 <i>todo-app/todo-backend/docker-compose.yml</i> 文件，让它能配合上一个练习中的 Node 应用工作。

只要求访问计数器这一项功能能正常工作。

</div>

### 在开发中使用容器

开发软件时，容器化可以通过多种方式改善你的工作体验。最有用的场景之一，是省去重复安装和配置工具的麻烦。

把整个开发环境搬进容器未必是最好的选择，但如果你想这么做，也完全可行。本部分末尾我们会再回到这个想法。在那之前，<i>Node 应用本身请放在容器外运行</i>。

前面练习中的应用使用了 MongoDB。我们到 [Docker Hub](https://hub.docker.com/) 上找一个 MongoDB 镜像。Docker Hub 是 Docker 默认拉取镜像的地方，你也可以使用其他镜像仓库，不过既然我们已经深深扎进 Docker，它就是个好选择。简单搜索一下，就能找到 [https://hub.docker.com/_/mongo](https://hub.docker.com/_/mongo)

新建一个名为 <i>todo-app/todo-backend/docker-compose.dev.yml</i> 的 yaml 文件，内容如下：

```yml
version: '3.8'

services:
  mongo:
    image: mongo
    ports:
      - 3456:27017
    environment:
      MONGO_INITDB_ROOT_USERNAME: root
      MONGO_INITDB_ROOT_PASSWORD: example
      MONGO_INITDB_DATABASE: the_database
```

上面定义的前两个环境变量的含义，在 Docker Hub 页面上有说明：

> <i>这两个变量配合使用，会创建一个新用户并设置其密码。该用户创建在 admin 身份认证数据库中，被赋予 root 角色，即「超级用户」角色。</i>

最后一个环境变量 *MONGO\_INITDB\_DATABASE* 告诉 MongoDB 用这个名字创建一个数据库。

可以用 _-f_ 标志指定 Docker Compose 命令要使用的<i>文件</i>，例如 _docker-compose -f docker-compose.dev.yml up_。现在我们可能有多个文件，这就很有用了。

现在用 _docker-compose -f docker-compose.dev.yml up -d_ 启动 MongoDB。加上 _-d_ 它会在后台运行。用 _docker-compose -f docker-compose.dev.yml logs -f_ 查看输出日志，其中的 _-f_ 表示<i>持续跟踪</i>（follow）日志。

如前所述，目前我们<strong>不想</strong>在容器里运行 Node 应用。应用本身处在容器中时做开发是一个挑战，我们会在本部分稍后探讨这种做法。

先在你的机器上运行熟悉的 _npm install_ 来准备好 Node 应用，然后带上相应的环境变量启动应用。你可以修改代码把它们设为默认值，或者使用 .env 文件。把这些密钥放到 GitHub 上并无大碍，因为它们只用于本地开发环境。我直接把它们写在 _npm run dev_ 命令里，方便你复制粘贴。

```bash
$ MONGO_URL=mongodb://localhost:3456/the_database npm run dev
```

这还不够：我们需要在容器内创建一个有权访问的用户。访问 http://localhost:3000/todos 会出现身份认证错误：

```bash
[nodemon] 2.0.12
[nodemon] to restart at any time, enter `rs`
[nodemon] watching path(s): *.*
[nodemon] watching extensions: js,mjs,json
[nodemon] starting `node ./bin/www`
(node:37616) UnhandledPromiseRejectionWarning: MongoError: command find requires authentication
    at MessageStream.messageHandler (/Users/mluukkai/opetus/docker-fs/container-app/express-app/node_modules/mongodb/lib/cmap/connection.js:272:20)
    at MessageStream.emit (events.js:314:20)
```

### 绑定挂载与数据库初始化

在 [MongoDB 的 Docker Hub](https://hub.docker.com/_/mongo) 页面的「Initializing a fresh instance」一节中，说明了如何执行 JavaScript 来初始化数据库并为它创建用户。

练习项目里有文件 <i>todo-app/todo-backend/mongo/mongo-init.js</i>，内容如下：

```js
db.createUser({
  user: 'the_username',
  pwd: 'the_password',
  roles: [
    {
      role: 'dbOwner',
      db: 'the_database',
    },
  ],
});

db.createCollection('todos');

db.todos.insert({ text: 'Write code', done: true });
db.todos.insert({ text: 'Learn about containers', done: false });
```

这个文件会用一个用户和几条待办事项初始化数据库。接下来需要让它在启动时进入容器。

我们可以 FROM mongo 创建一个新镜像，再把文件 COPY 进去；也可以用<i>绑定挂载</i>（bind mount）把 <i>mongo-init.js</i> 文件挂载到容器中。我们采用后一种。

绑定挂载就是把宿主机上的一个文件与容器中的一个文件绑定起来。可以在 _container run_ 时加上 _-v_ 标志，语法是 _-v FILE-IN-HOST:FILE-IN-CONTAINER_。既然我们已经学过 Docker Compose，这里就略过这种做法。在 docker-compose 中，绑定挂载声明在 <i>volumes</i> 键下面。除此之外格式相同，先写宿主机，再写容器：

```yml
  mongo:
    image: mongo
    ports:
     - 3456:27017
    environment:
      MONGO_INITDB_ROOT_USERNAME: root
      MONGO_INITDB_ROOT_PASSWORD: example
      MONGO_INITDB_DATABASE: the_database
      # highlight-start
    volumes: 
      - ./mongo/mongo-init.js:/docker-entrypoint-initdb.d/mongo-init.js
      # highlight-end
```

绑定挂载的结果是：宿主机 mongo 文件夹中的 <i>mongo-init.js</i> 与容器 /docker-entrypoint-initdb.d 目录中的 <i>mongo-init.js</i> 是同一个文件。任何一边的修改在另一边都能看到。我们在运行期间不需要做任何修改，但这将是在容器中开发软件的关键。

运行 _docker-compose -f docker-compose.dev.yml down --volumes_ 确保没有任何残留，再用 _docker-compose -f docker-compose.dev.yml up_ 从头启动，初始化数据库。

如果看到类似这样的错误：

```bash
mongo_database | failed to load: /docker-entrypoint-initdb.d/mongo-init.js
mongo_database | exiting with code -3
```

你可能遇到了读取权限问题。在使用数据卷时，这并不少见。对于上面这种情况，可以用 _chmod a+r mongo-init.js_，它会让所有人都能读取该文件。使用 _chmod_ 时要小心，因为授予更多权限可能带来安全问题。只对你电脑上的 mongo-init.js 使用 _chmod_。

现在带上正确的环境变量启动 Express 应用，应该可以工作了：

```bash
$ MONGO_URL=mongodb://the_username:the_password@localhost:3456/the_database npm run dev
```

检查一下 http://localhost:3000/todos 是否返回所有待办事项。它应该返回我们初始化的那两条。我们可以、也应该用 Postman 测试应用的基本功能，例如添加或删除一条待办事项。

### 用数据卷持久化数据

默认情况下，容器不会保留我们的数据。关闭 mongo 容器后，数据可能找得回来，也可能找不回来。

这里恰好是数据会保留下来的少见情况，因为制作 Mongo Docker 镜像的开发者定义了要使用的数据卷：[https://github.com/docker-library/mongo/blob/cb8a419053858e510fc68ed2d69415b3e50011cb/4.4/Dockerfile#L113](https://github.com/docker-library/mongo/blob/cb8a419053858e510fc68ed2d69415b3e50011cb/4.4/Dockerfile#L113) 这一行指示 Docker 保留这些目录中的数据。

存储数据有两种不同的方法：

- 在你的文件系统中指定一个位置（称为绑定挂载）
- 让 Docker 决定数据存在哪里（数据卷）

只要你<i>确实</i>需要避免数据被删除，在大多数情况下我更喜欢第一种。我们用 docker-compose 实际看看这两种做法：

```yml
services:
  mongo:
    image: mongo
    ports:
     - 3456:27017
    environment:
      MONGO_INITDB_ROOT_USERNAME: root
      MONGO_INITDB_ROOT_PASSWORD: example
      MONGO_INITDB_DATABASE: the_database
    volumes:
      - ./mongo/mongo-init.js:/docker-entrypoint-initdb.d/mongo-init.js
      - ./mongo_data:/data/db # highlight-line
```

上面的配置会在你的本地文件系统中创建一个名为 *mongo\_data* 的目录，并把它映射到容器中的 _/data/db_。也就是说，_/data/db_ 中的数据存在容器之外，但容器仍能访问！别忘了把这个目录加入 .gitignore。

用具名数据卷（named volume）可以达到类似的效果：

```yml
services:
  mongo:
    image: mongo
    ports:
     - 3456:27017
    environment:
      MONGO_INITDB_ROOT_USERNAME: root
      MONGO_INITDB_ROOT_PASSWORD: example
      MONGO_INITDB_DATABASE: the_database
    volumes:
      - ./mongo/mongo-init.js:/docker-entrypoint-initdb.d/mongo-init.js
      - mongo_data:/data/db # highlight-line

volumes:
  mongo_data:
```

这样数据卷就创建好了，但由 Docker 管理。启动应用（_docker-compose -f docker-compose.dev.yml up_）之后，可以用 _docker volume ls_ 列出数据卷，用 _docker volume inspect_ 查看某一个，还可以用 _docker volume rm_ 删除它们。它仍然存放在你的本地文件系统里，但要弄清<i>具体在哪里</i>，可能不像前一种方式那么简单。

<div class="tasks">

### 练习 12.7.

#### 练习 12.7：写一点 MongoDB 代码

注意，本练习假定你已经完成了练习 12.5 之后教材中的所有配置。todo 应用的后端仍应<i>在容器外</i>运行，目前只把 MongoDB 容器化。

todo 应用中，获取单条待办事项（GET <i>/todos/:id</i>）和更新单条待办事项（PUT <i>/todos/:id</i>）的路由没有正确实现。请修复代码。

</div>

### 调试容器中的问题

> <i>写代码时，你很可能会遇到所有东西都坏掉的情况。</i>

> \- Matti Luukkainen

用容器开发时，我们需要学习新的调试工具，因为不能什么都靠「console.log」。代码有 bug 时，你通常处于至少还有某些东西能运行的状态，可以从那里往下推进。配置则往往只有两种状态：1. 能用，或 2. 坏了。我们来介绍几个在应用处于后一种状态时能帮上忙的工具。

开发软件时，你可以稳妥地一步一步推进，随时验证写好的代码是否符合预期。做配置时往往不是这样：你正在写的配置可能直到写完的那一刻之前都是坏的。所以当你写了一大段 docker-compose.yml 或 Dockerfile 却不工作时，需要停下来想一想，有哪些办法可以确认某个环节是正常的。

<i>质疑一切</i>（Question Everything）在这里依然适用。正如[第 3 部分](https://fullstackopen.com/en/part3/saving_data_to_mongo_db)所说：关键在于有条理。问题可能出在任何地方，所以<i>你必须质疑一切</i>，逐一排除所有可能的错误来源。

对我自己来说，最有价值的调试方法是停下来想一想自己到底要达成什么，而不是一个劲地拿头撞问题。往往会有一个简单的替代方案，或者快速 Google 一下就能让我继续前进。

#### exec

Docker 命令 [exec](https://docs.docker.com/engine/reference/commandline/exec/) 是个重量级工具。容器正在运行时，可以用它直接跳进容器内部。

我们在后台启动一个 Web 服务器，做一点调试，让它运行起来，并在浏览器中显示「Hello, exec!」。我们选用 [Nginx](https://www.nginx.com/)，它除了其他功能之外，还能提供静态 HTML 文件服务。它有一个默认的 index.html，我们可以替换掉。

```bash
$ docker container run -d nginx
```

好，现在的问题是：

- 浏览器应该访问哪里？
- 它到底有没有在运行？

后一个问题我们知道怎么回答：列出正在运行的容器。

```bash
$ docker container ls
CONTAINER ID   IMAGE           COMMAND                  CREATED              STATUS                      PORTS     NAMES
3f831a57b7cc   nginx           "/docker-entrypoint.…"   About a minute ago   Up About a minute           80/tcp    keen_darwin
```

没错！第一个问题也有了答案。从上面的输出看，它监听的是 80 端口。

我们把它关掉，加上 _-p_ 标志重新启动，让浏览器能够访问它。

```bash
$ docker container stop keen_darwin
$ docker container rm keen_darwin

$ docker container run -d -p 8080:80 nginx
```

访问 http://localhost:8080 看看应用。看来应用显示的消息不对！我们直接跳进容器里修好它。浏览器保持打开，这次修复不需要关闭容器。我们在容器内执行 bash，标志 _-it_ 保证我们能与容器交互：

```bash
$ docker container ls
CONTAINER ID   IMAGE     COMMAND                  CREATED              STATUS              PORTS                                   NAMES
7edcb36aff08   nginx     "/docker-entrypoint.…"   About a minute ago   Up About a minute   0.0.0.0:8080->80/tcp, :::8080->80/tcp   wonderful_ramanujan

$ docker exec -it wonderful_ramanujan bash
root@7edcb36aff08:/#
```

进来之后，需要找到有问题的文件并替换它。快速 Google 一下可知，这个文件就是 _/usr/share/nginx/html/index.html_。

我们进入该目录并删除这个文件。

```bash
root@7edcb36aff08:/# cd /usr/share/nginx/html/
root@7edcb36aff08:/# rm index.html
```

现在访问 http://localhost:8080/，可以确认删对了文件：页面显示 404。我们用内容正确的文件替换它：

```bash
root@7edcb36aff08:/# echo "Hello, exec!" > index.html
```

刷新页面，我们的消息就显示出来了！现在知道如何用 exec 与容器交互了。记住，容器一旦删除，所有修改都会丢失。要保留修改，必须像[上一节](https://fullstackopen.com/en/part12/introduction_to_containers#other-docker-commands)那样使用 _commit_。

<div class="tasks">

### 练习 12.8.

#### 练习 12.8：Mongo 命令行界面

> 用 _script_ 记录你的操作，把文件保存为 script-answers/exercise12_8.txt

在上一个练习的 MongoDB 运行期间，用 mongo 命令行界面（CLI）访问数据库。可以借助 docker exec 做到。然后用 CLI 添加一条新的待办事项。

进入容器后，打开 CLI 的命令是 _mongosh_

mongo CLI 需要用户名和密码标志才能正确通过身份认证。标志 _-u root -p example_ 应该可以用，这些值来自 docker-compose.dev.yml。

* 第 1 步：运行 MongoDB
* 第 2 步：用 docker exec 进入容器
* 第 3 步：打开 mongo cli

连接到 mongo cli 后，可以让它显示其中的数据库：

```bash
> show dbs
admin         0.000GB
config         0.000GB
local         0.000GB
the_database  0.000GB
```

切换到正确的数据库：

```bash
> use the_database
```

最后查看有哪些集合（collection）：

```bash
> show collections
todos
```

现在可以访问这些集合中的数据了：

```bash
> db.todos.find({})
{ "_id" : ObjectId("611e54b688ddbb7e84d3c46b"), "text" : "Write code", "done" : true }
{ "_id" : ObjectId("611e54b688ddbb7e84d3c46c"), "text" : "Learn about containers", "done" : false }
```

插入一条新的待办事项，text 为「Increase the number of tools in my toolbelt」，done 状态为 false。参阅[文档](https://docs.mongodb.com/v4.4/reference/method/db.collection.insertOne/#mongodb-method-db.collection.insertOne)了解如何添加。

确认在 Express 应用和 Mongo CLI 查询中都能看到这条新待办事项。

</div>

### Redis

[Redis](https://redis.io/) 是一个[键值](https://redis.com/nosql/key-value-databases/)（key-value）数据库。与 MongoDB 等相比，存进键值存储的数据结构更松散一些，例如没有集合或表，里面只是一块块数据，可以根据附在数据（即<i>值</i>，value）上的<i>键</i>（key）把它取出来。

默认情况下 Redis <i>在内存中</i>工作，也就是说它不会持久保存数据。

Redis 一个极好的用途是充当<i>缓存</i>（cache）。缓存常用来存放原本获取起来很慢的数据，一直保存到数据失效为止。缓存失效后，再重新获取数据并存回缓存。

Redis 和容器没有任何关系。不过既然我们已经能给应用添加<i>任意</i>第三方服务，何不学一个新的呢。

<div class="tasks">

### 练习 12.9. - 12.11.

#### 练习 12.9：为项目配置 Redis

Express 服务器已经配置为使用 Redis，只缺 *REDIS_URL* 环境变量。应用会用这个环境变量连接 Redis。通读 [Redis 的 Docker Hub 页面](https://hub.docker.com/_/redis)，在 <i>todo-app/todo-backend/docker-compose.dev.yml</i> 中 mongo 后面再定义一个服务，把 Redis 加进去：

```yml
services:
  mongo:
    ...
  redis:
    ???
```

Docker Hub 页面没有提供全部信息，我们可以借助 Google。像下面这样就能找到 Redis 的默认端口：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/redis_port_by_google.png)

不试一下就无从知道配置是否有效。应用不会自己开始使用 Redis，那是下一个练习的事。

Redis 配置好并启动后，重启后端，并给它 <i>REDIS\_URL</i>，其形式为 <i>redis://host:port</i>

```bash
$ REDIS_URL=insert-redis-url-here MONGO_URL=mongodb://localhost:3456/the_database npm run dev
```

现在可以测试配置了，在 Express 服务器中（例如文件 <i>routes/index.js</i>）

```js
const redis = require('../redis')
```

加入上面这一行。如果什么都没发生，说明配置正确。否则服务器会崩溃：

```bash
events.js:291
      throw er; // Unhandled 'error' event
      ^

Error: Redis connection to localhost:637 failed - connect ECONNREFUSED 127.0.0.1:6379
    at TCPConnectWrap.afterConnect [as oncomplete] (net.js:1144:16)
Emitted 'error' event on RedisClient instance at:
    at RedisClient.on_error (/Users/mluukkai/opetus/docker-fs/container-app/express-app/node_modules/redis/index.js:342:14)
    at Socket.<anonymous> (/Users/mluukkai/opetus/docker-fs/container-app/express-app/node_modules/redis/index.js:223:14)
    at Socket.emit (events.js:314:20)
    at emitErrorNT (internal/streams/destroy.js:100:8)
    at emitErrorCloseNT (internal/streams/destroy.js:68:3)
    at processTicksAndRejections (internal/process/task_queues.js:80:21) {
  errno: -61,
  code: 'ECONNREFUSED',
  syscall: 'connect',
  address: '127.0.0.1',
  port: 6379
}
[nodemon] app crashed - waiting for file changes before starting...
```

#### 练习 12.10：

项目里已经安装了 [https://www.npmjs.com/package/redis](https://www.npmjs.com/package/redis)，并有两个「promise 化」的函数：getAsync 和 setAsync。

- setAsync 函数接收键和值，用这个键存储值。

- getAsync 函数接收键，在 promise 中返回值。

实现一个待办事项计数器，把已创建的待办事项数量保存到 Redis：

- 第 1 步：每当收到添加待办事项的请求时，计数器加一。
- 第 2 步：创建一个 GET /statistics 接口地址，用来查询使用情况的元数据。格式应为如下 JSON：

```json
{
  "added_todos": 0
}
```

#### 练习 12.11：

> 用 _script_ 记录你的操作，把文件保存为 script-answers/exercise12_11.txt

如果应用的行为不符合预期，直接访问数据库可能有助于定位问题。我们来试试如何用 [redis-cli](https://redis.io/topics/rediscli) 访问数据库。

- 用 _docker exec_ 进入 redis 容器，打开 redis-cli。
- 用 _[KEYS *](https://redis.io/commands/keys)_ 找到你用过的键
- 用 [GET](https://redis.io/commands/get) 命令查看该键的值
- 把计数器的值设为 9001，在[这里](https://redis.io/commands/)找到正确的命令
- 刷新页面 http://localhost:3000/statistics，确认新值生效
- 用 postman 创建一条新待办事项，在 redis-cli 中确认计数器相应增加了
- 在 cli 中删除这个键，确认添加新待办事项时计数器仍然正常工作

</div>

### 用 Redis 持久化数据

上一节提到，<i>默认情况下</i> Redis 不持久保存数据。不过开启持久化很容易，只需按照 [Docker hub 页面](https://hub.docker.com/_/redis)的说明，用另一条命令启动 Redis：

```yml
services:
  redis:
    # Everything else
    command: ['redis-server', '--appendonly', 'yes'] # Overwrite the CMD
    volumes: # Declare the volume
      - ./redis_data:/data
```

现在数据会持久保存到宿主机的 <i>redis_data</i> 目录中。
别忘了把这个目录加入 .gitignore！

#### Redis 的其他功能

除了对键和值做 GET、SET、DEL 操作，Redis 还能做很多事。例如它可以让键自动过期，在用 Redis 作缓存时这是非常有用的功能。

Redis 还可以用来实现所谓的[发布-订阅](https://en.wikipedia.org/wiki/Publish%E2%80%93subscribe_pattern)（publish-subscribe，简称 PubSub）模式，这是分布式应用的一种异步通信机制。在这种场景下，Redis 充当两个或多个应用之间的<i>消息代理</i>（message broker）。一些应用把消息发给 Redis 来<i>发布</i>消息；消息到达后，Redis 通知<i>订阅</i>了这些消息的各方。

<div class="tasks">

### 练习 12.12.

#### 练习 12.12：在 Redis 中持久化数据

确认数据默认不会持久保存：运行 _docker-compose -f docker-compose.dev.yml down_ 和 _docker-compose -f docker-compose.dev.yml up_ 之后，计数器的值被重置为 0。

然后为 Redis 数据创建一个数据卷（通过修改 <i>todo-app/todo-backend/docker-compose.dev.yml </i>），确认运行 _docker-compose -f docker-compose.dev.yml down_ 和 _docker-compose -f docker-compose.dev.yml up_ 后数据依然保留。

</div>
