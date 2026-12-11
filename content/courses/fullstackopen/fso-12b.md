> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

在上一节中，我们使用了两个不同的基础镜像：ubuntu和node，并做了一些手工工作来获得一个简单的 "Hello, World!"运行。在这个过程中，我们学到的工具和命令将是有帮助的。在本节中，我们将学习如何为我们的应用构建镜像和配置环境。我们将从一个普通的Express/Node.js后端开始，在此基础上建立其他服务，包括MongoDB数据库。

### Dockerfile

我们可以创建一个包含 "Hello, World!"应用的新镜像，而不是通过复制里面的文件来修改一个容器。这方面的工具是Dockerfile。Dockerfile是一个简单的文本文件，包含创建镜像的所有指令。让我们从 "Hello, World!"应用创建一个Dockerfile的例子。

如果你还没有，在你的机器上创建一个目录，并在该目录下创建一个名为<i>Dockerfile</i>的文件。让我们也在Dockerfile旁边放一个<i>index.js</i>，包含_console.log(''Hello, World!')_。你的目录结构应该是这样的。

```
├── index.js
└── Dockerfile
```

在这个Docker文件中，我们将告诉镜像三件事。

- 使用node:16作为我们镜像的基础

- 在镜像中包含index.js，这样我们就不需要手动将其复制到容器中。

- 当我们从镜像中运行一个容器时，使用node来执行index.js文件。

上面的愿望将转化为一个基本的Docker文件。放置这个文件的最佳位置通常是在项目的根部。

产生的<i>Dockerfile</i>如下所示：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY ./index.js ./index.js

CMD node index.js
```

FROM指令将告诉Docker，镜像的基础应该是node:16。COPY指令将把主机上的文件<i>index.js</i>复制到镜像中的同名文件。CMD指令讲述了使用_docker run_时的情况。CMD是默认的指令，然后可以用镜像名称后给出的参数来覆盖。如果你忘记了，请看_docker run --help_。

WORKDIR指令是为了确保我们不干扰镜像的内容而悄悄加入的。它将保证所有下面的命令都将<i>/usr/src/app</i>设置为工作目录。如果该目录不存在于基本镜像中，它将被自动创建。

如果我们不指定一个WORKDIR，我们就有可能意外地覆盖重要的文件。如果你用_docker run node:16 ls_检查node:16镜像的根（_/_），你可以注意到所有已经包含在镜像中的目录和文件。

现在我们可以使用命令_docker build_来构建一个基于Docker文件的镜像。让我们用一个额外的标志来完善这个命令。_-t_，这将帮助我们命名镜像。

```bash
$ docker build -t fs-hello-world .
[+] Building 3.9s (8/8) FINISHED
...
```

所以结果是 "docker please build with tag fs-hello-world the Dockerfile in this directory"。你可以指向任何Docker文件，但在我们的例子中，一个简单的点将意味着<i>这个</i>目录中的Docker文件。这就是为什么该命令以句号结束。构建完成后，你可以用_docker run fs-hello-world_运行它。

由于图像只是文件，它们可以被随意移动、下载和删除。你可以用_docker image ls_列出你在本地的图像，用_docker image rm_删除它们。用_docker image --help_查看你还有哪些可用的命令。

### More meaningful image

把Express服务器移到一个容器里应该和把 "Hello, World!"应用移到一个容器里一样简单。唯一的区别是，有更多的文件。幸好_COPY_ 指令可以处理所有这些。让我们删除index.js并创建一个新的Express服务器。让我们使用[express-generator](https://expressjs.com/en/starter/generator.html)来创建一个基本的Express应用骨架。

```bash
$ npx express-generator
  ...

  install dependencies:
    $ npm install

  run the app:
    $ DEBUG=playground:* npm start
```

首先，让我们运行这个应用来了解一下我们刚刚创建的东西。注意，运行应用的命令可能与你不同，我的目录被称为playground。

```bash
$ npm install
$ DEBUG=playground:* npm start
  playground:server Listening on port 3000 +0ms
```

很好，所以现在我们可以导航到[http://localhost:3000](http://localhost:3000)，应用正在那里运行。

基于之前的例子，容器化应该是比较容易的。

- 使用节点作为基础

- 设置工作目录，这样我们就不会干扰到基础镜像的内容了

- 把这个目录下的所有文件都复制到镜像上

- 用DEBUG=playground:* npm start开始。

让我们把下面的Docker文件放在项目的根目录下。

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

CMD DEBUG=playground:* npm start
```

让我们用_docker build -t express-server ._的命令从Docker文件中构建镜像，然后用_docker run -p 3123:3000 express-server_运行它。_-p_标志将通知Docker，主机上的一个端口应该被打开并指向容器中的一个端口。其格式是_-p host-port:application-port_。

```bash
$ docker run -p 3123:3000 express-server

> playground@0.0.0 start
> node ./bin/www

Tue, 29 Jun 2021 10:55:10 GMT playground:server Listening on port 3000
```

> 如果你的标记不起作用，跳到下一节。这里有一个解释，为什么即使你正确地遵循了这些步骤，它也可能不工作。

应用现在正在运行!让我们通过向[http://localhost:3123/](http://localhost:3123/)发送一个GET请求来测试它。

目前，关闭它是一个令人头痛的问题。使用另一个终端和_docker kill_命令来杀死这个应用。_docker kill_将向应用发送一个杀戮信号（SIGKILL），迫使它关闭。它需要容器的名称或ID作为参数。

顺便说一下，当使用id作为参数时，ID的开头足以让Docker知道我们指的是哪个容器。

```bash
$ docker container ls
  CONTAINER ID   IMAGE            COMMAND                  CREATED         STATUS         PORTS                                       NAMES
  48096ca3ffec   express-server   "docker-entrypoint.s…"   9 seconds ago   Up 6 seconds   0.0.0.0:3123->3000/tcp, :::3123->3000/tcp   infallible_booth

$ docker kill 48
  48
```

在未来，让我们在_-p_的两边使用相同的端口。这样我们就不必记住我们碰巧选择了哪一个。

#### Fixing potential issues we created by copy-pasting

为了创建一个更全面的Docker文件，我们需要改变几个步骤。甚至可能因为我们跳过了一个重要的步骤，上面的例子并不是在所有情况下都有效。

当我们在机器上运行npm安装时，在某些情况下，**节点包管理器**可能会在安装步骤中安装操作系统的特定依赖。我们可能会不小心用COPY指令将非功能性的部分转移到镜像中。如果我们把<i>node_modules</i>目录复制到镜像中，这很容易发生。

当我们建立镜像时，这是一个需要记住的关键问题。最好是在构建过程中做大多数事情，比如在容器内运行_npm install_，而不是在构建前做这些事情。简单的经验法则是，只复制你要推送到GitHub的文件。构建工件或依赖关系不应该被复制，因为它们可以在构建过程中被安装。

我们可以使用<i>.dockerignore</i>来解决这个问题。.dockerignore这个文件与.gitignore非常相似，你可以用它来防止不需要的文件被复制到你的镜像中。该文件应该放在Dockerfile的旁边。下面是一个可能的<i>.dockerignore</i>的内容

```
.dockerignore
.gitignore
node_modules
Dockerfile
```

然而，在我们的案例中，.dockerignore并不是唯一需要的东西。我们将需要在构建步骤中安装依赖项。_Dockerfile_改变为。

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm install # highlight-line

CMD DEBUG=playground:* npm start
```

npm的安装可能会有风险。与其使用npm install，npm提供了一个更好的安装依赖项的工具，即_ci_命令。

ci和install之间的区别。

- install可能会更新package-lock.json

- install 可能会安装不同版本的依赖关系，如果你在依赖关系的版本里有 ^ 或 ~。

- 在安装任何东西之前，ci会删除node_modules文件夹

- ci将遵循package-lock.json，不改变任何文件。

所以简而言之：_ci_创建可靠的构建，而_install_是在你想安装新的依赖时使用的。

由于我们在构建步骤中没有安装任何新的东西，而且我们不希望版本突然改变，我们将使用_ci_。

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci # highlight-line

CMD DEBUG=playground:* npm start
```

甚至更好的是，我们可以使用_npm ci --only=production_来不浪费时间安装开发依赖。

> 正如你在对比列表中注意到的；npm ci会删除node_modules文件夹，所以创建.dockerignore并不重要。然而，当你想优化你的构建过程时，.dockerignore是一个了不起的工具。我们将在后面简要地谈一谈这些优化。

现在Docker文件应该又能工作了，用_docker build -t express-server . && docker run -p 3000:3000 express-server_试试。

> 注意，我们在这里用&&连接了两个bash命令。我们可以通过单独运行这两个命令来获得（几乎）同样的效果。当用&&串联命令时，如果一个命令失败了，串联中的下一个命令将不会被执行。

我们在CMD中为npm启动设置了一个环境变量_DEBUG=playground:*_。然而，通过Dockerfiles，我们也可以使用指令ENV来设置环境变量。让我们这么做吧。

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci

ENV DEBUG=playground:* # highlight-line

CMD npm start # highlight-line
```

> <i>如果你想知道DEBUG环境变量的作用，请阅读[这里](http://expressjs.com/en/guide/debugging.html#debugging-express)。</i>。

#### Dockerfile best practices

在创建图像时，你应该遵循两条经验法则。

- 尽量创建一个**安全的**的图像

- 尽量创造一个**小的图像

较小的映像由于具有较少的攻击表面积而更加安全，较小的映像在部署管道中也移动得更快。

Snyk有一个伟大的清单，列出了节点/表达式容器化的10个最佳实践。阅读这些[这里](https://snyk.io/blog/10-best-practices-to-containerize-nodejs-web-applications-with-docker/)。

我们还有一个很大的疏忽，就是以root身份运行应用，而不是使用一个权限较低的用户。让我们对Docker文件做一个最后的修正。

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

### Exercise 12.5.

#### Exercise 12.5: Containerizing a Node application

你在第一个练习中克隆或复制的仓库包含一个todo-app。请看todo-app/todo-backend并通读README。我们暂时不碰todo-frontend。

步骤1.通过创建一个<i>todo-app/todo-backend/Dockerfile</i>和构建一个镜像，将todo-backend容器化。

第2步。在打开正确的端口的情况下运行todo-backend镜像。确保通过浏览器使用 http://localhost:3000/ （或其他端口，如果你这样配置）时，访问计数器会增加。

提示。在开始容器化之前，在容器外运行应用来检查它。

</div>

### Using docker-compose

在上一节中，我们创建了express-server，并知道它在3000端口运行，然后用_docker build -t express-server . && docker run -p 3000:3000 express-server_运行它。这看起来已经是你需要放到脚本中去记忆的东西了。幸运的是，Docker为我们提供了一个更好的解决方案。

[Docker-compose](https://docs.docker.com/compose/)是另一个神奇的工具，它可以帮助我们管理容器。让我们开始使用docker-compose，因为它可以帮助我们节省一些配置的时间，当我们学习更多关于容器的知识。

从这个链接安装docker-compose工具： [https://docs.docker.com/compose/install/](https://docs.docker.com/compose/install/)

让我们检查一下它是否工作。

```bash
$ docker-compose -v
docker-compose version 1.29.2, build 5becea4c
```

现在我们可以把之前的咒语变成一个yaml文件。关于yaml文件最好的部分是你可以把这些文件保存到Git仓库里

创建文件**docker-compose.yml**，并把它放在项目的根目录下，紧挨着Docker文件。该文件内容为

```yaml
version: '3.8'            # Version 3.8 is quite new and should work

services:
  app:                    # The name of the service, can be anything
    image: express-server # Declares which image to use
    build: .              # Declares where to build if image is not found
    ports:                # Declares the ports to publish
      - 3000:3000
```

每一行的含义都以注释的形式解释。如果你想看到完整的规范，请看[文档](https://docs.docker.com/compose/compose-file/compose-file-v3/)。

现在我们可以使用_docker-compose up_来构建和运行该应用。如果我们想重建图像，可以使用_docker-compose up --build_。

你也可以用_docker-compose up -d_ (_-d_表示分离)在后端运行应用，用_docker-compose down_关闭它。

创建像这样的文件，<i>声明</i>你想要的东西，而不是你需要按特定顺序/特定次数运行的脚本文件，通常是一个很好的做法。

<div class="tasks">

### Exercise 12.6.

#### Exercise 12.6: docker-compose

创建一个<i>todo-app/todo-backend/docker-compose.yml</i>文件，与之前练习中的节点应用一起使用。

访问计数器是唯一需要工作的功能。

</div>

### Utilizing containers in development

当你在开发软件时，容器化可以用各种方式来提高你的生活质量。最有用的情况之一是绕过了两次安装和配置工具的需要。

把你的整个开发环境移到一个容器中可能不是最好的选择，但如果这是你想要的，那是可行的。我们将在本章节的最后重新审视这个想法。但在那之前，<i>在容器之外运行node应用本身</i>。

我们在前面的练习中遇到的应用使用MongoDB。让我们探索[Docker Hub](https://hub.docker.com/)，找到一个MongoDB镜像。Docker Hub是Docker拉取镜像的默认地点，你也可以使用其他注册表，但由于我们已经深入到Docker中，所以这是一个不错的选择。通过快速搜索，我们可以找到[https://hub.docker.com/_/mongo](https://hub.docker.com/_/mongo)

创建一个新的yaml，名为<i>todo-app/todo-backend/docker-compose.dev.yml</i>，看起来如下。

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

上面定义的两个第一环境变量的含义在Docker Hub页面上有解释。

> <i>这些变量结合起来使用，可以创建一个新的用户并设置该用户的密码。这个用户在管理员认证数据库中被创建，并被赋予root的角色，这是一个 "超级用户 "角色。</i>

最后一个环境变量*MONGO\_INITDB\_DATABASE*将告诉MongoDB以该名称创建一个数据库。

你可以使用_-f_标志来指定一个<i>文件</i>来运行Docker Compose命令，例如：_docker-compose -f docker-compose.dev.yml up_。现在，我们可能有多个它's useful.

现在用_docker-compose -f docker-compose.dev.yml up -d_启动MongoDB。使用_-d_，它将在后端运行。你可以用_docker-compose -f docker-compose.dev.yml logs -f_查看输出日志。那里的_-f_将确保我们<i>遵循</i>日志。

如前所述，目前我们<strong>不</strong>想在容器中运行Node应用。在应用本身处于容器内时进行开发是一个挑战。我们将在本章节的后面探讨这个选项。

首先在你的机器上运行老式的_npm install_来设置Node应用。然后用相关的环境变量启动应用。你可以修改代码，将它们设置为默认值，或者使用.env文件。把这些密钥放到GitHub上没有什么坏处，因为它们只在你的本地开发环境中使用。我只是把它们和_npm run dev_放在一起，帮助你复制粘贴。

```bash
$ MONGO_URL=mongodb://localhost:3456/the_database npm run dev
```

这还不够，我们需要创建一个用户，以便在容器中获得授权。url http://localhost:3000/todos 导致了一个认证错误。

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

### Bind mount and initializing the database

在[MongoDB Docker Hub](https://hub.docker.com/_/mongo)页面的 "初始化一个新实例 "下有关于如何执行JavaScript来初始化数据库和用户的信息。

练习项目有文件<i>todo-app/todo-backend/mongo/mongo-init.js</i>，内容如下。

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

这个文件将用一个用户和一些todos来初始化数据库。接下来，我们需要在启动时将其放入容器中。

我们可以创建一个新的镜像 FROM mongo 并将文件复制到里面，或者我们可以使用 <i>bind mount</i> 将文件 <i>mongo-init.js</i> 挂到容器中。让我们来做后者。

绑定挂载是将主机上的文件与容器中的文件绑定的行为。我们可以用_container run_添加一个_-v_标志。语法是_-v FILE-IN-HOST:FILE-IN-CONTAINER_。因为我们已经学习了Docker Compose，所以我们跳过这个。绑定挂载在docker-compose的<i>volumes</i>键下声明。否则格式是一样的，先是主机，然后是容器。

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

绑定挂载的结果是，主机的mongo文件夹中的文件<i>mongo-init.js</i>与容器的/docker-entrypoint-initdb.d目录中的<i>mongo-init.js</i>文件相同。对任何一个文件的修改都可以在另一个文件中使用。我们不需要在运行时做任何改变。但这将是在容器中开发软件的关键。

运行_docker-compose -f docker-compose.dev.yml down --volumes_以确保没有任何东西被留下，然后用_docker-compose -f docker-compose.dev.yml up_从一张白纸开始初始化数据库。

如果你看到类似这样的错误。

```bash
mongo_database | failed to load: /docker-entrypoint-initdb.d/mongo-init.js
mongo_database | exiting with code -3
```

你可能有一个读取权限问题。在处理卷的时候，它们并不罕见。在上述情况下，你可以使用_chmod a+r mongo-init.js_，这将给予每个人对该文件的读取权限。使用_chmod_时要小心，因为授予更多的权限可能是一个安全问题。只在你电脑上的mongo-init.js上使用_chmod_。

现在用正确的环境变量启动Express应用应该可以了。

```bash
$ MONGO_URL=mongodb://the_username:the_password@localhost:3456/the_database npm run dev
```

让我们检查一下 http://localhost:3000/todos 是否返回所有的 todos。它应该返回我们初始化的两个todos。我们可以而且应该使用Postman来测试应用的基本功能，比如添加或删除一个todos。

### Persisting data with volumes

默认情况下，容器是不会保存我们的数据的。当你关闭mongo容器时，你可能会也可能不会拿回数据。

这是一种罕见的情况，它确实保留了数据，因为为Mongo制作Docker镜像的开发者已经定义了一个要使用的卷。[https://github.com/docker-library/mongo/blob/cb8a419053858e510fc68ed2d69415b3e50011cb/4.4/Dockerfile#L113](https://github.com/docker-library/mongo/blob/cb8a419053858e510fc68ed2d69415b3e50011cb/4.4/Dockerfile#L113) 这一行将指示Docker保留这些目录中的数据。

有两种不同的方法来存储数据。

- 在你的文件系统中声明一个位置(称为绑定挂载)

- 让Docker决定存储数据的位置（卷）。

在大多数情况下，只要你<i>真的</i>需要避免删除数据，我更喜欢第一种选择。让我们看看这两种方式在docker-compose中的应用。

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

上面将在你的本地文件系统中创建一个名为*mongo/data*的目录，并将其映射到容器中的_/data/db_。这意味着_/data/db_中的数据被存储在容器之外，但仍然可以被容器访问!只要记得把这个目录添加到.gitignore中。

类似的结果也可以用一个命名的卷来实现。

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

现在卷被创建，但由Docker管理。启动应用（_docker-compose -f docker-compose.dev.yml up_）后，你可以用_docker volume ls_列出卷，用_docker volume inspect_检查其中一个，甚至用_docker volume rm_删除它们。它仍然存储在你的本地文件系统中，但找出<i>哪里</i>可能不像以前的选项那样简单。

<div class="tasks">

### Exercise 12.7.

#### Exercise 12.7: Little bit of MongoDB coding

注意，这个练习假定你已经完成了练习12.5之后的材料中的所有配置。你仍然应该在容器外运行todo-app后端<i></i>，只是MongoDB暂时被容器化。

todo应用没有正确实现获取一个todo（GET <i>/todos/:id</i>）和更新一个todo（PUT <i>/todos/:id</i>）的路由。修复代码。

</div>

### Debugging issues in containers

> <i>在编码时，你很可能最终陷入一切都被破坏的境地。</i>。

> `- Matti Luukkainen

当使用容器开发时，我们需要学习新的调试工具，因为我们不能只是 "console.log "一切。当代码出现错误时，你可能经常处于这样一种状态，即至少有一些东西在工作，所以你可以从那里继续工作。配置最经常处于两种状态中的一种。1.工作或2.损坏。我们将介绍一些工具，当你的应用处于后一种状态时，它们可以提供帮助。

当开发软件时，你可以安全地一步一步地前进，一直验证你所编码的东西是否符合预期。通常，在做配置的时候，情况并非如此。你所写的配置可能在完成的那一刻才会被破坏。因此，当你写了很长的docker-compose.yml或Dockerfile而它没有工作时，你需要花点时间，想一想你可以通过各种方式来确认某些东西是否工作。

<i>Question Everything</i> is still applicable here. As said in [part 3](https://fullstackopen.com/en/part3/saving_data_to_mongo_db): The key is to be systematic. Since the problem can exist anywhere, <i>you must question everything</i>, and eliminate all possible sources of error one by one.

对我自己来说，最有价值的调试方法是停下来思考我想完成的任务，而不是一味地对着问题乱撞。通常情况下，有一个简单的、备用的解决方案或快速的谷歌搜索会让我继续前进。

#### exec

Docker命令[exec](https://docs.docker.com/engine/reference/commandline/exec/)是一个重击手。它可以用来在一个容器运行时直接跳入它。

让我们在后端启动一个Web服务器，做一点调试，让它运行并在浏览器中显示 "Hello, exec!"的信息。让我们选择[Nginx](https://www.nginx.com/)，除此之外，它是一个能够提供静态HTML文件的服务器。它有一个默认的index.html，我们可以替换它。

```bash
$ docker container run -d nginx
```

好的，现在的问题是。

- 我们的浏览器应该去哪里？

-它甚至在运行吗？

我们知道如何回答后者：通过列出运行中的容器。

```bash
$ docker container ls
CONTAINER ID   IMAGE           COMMAND                  CREATED              STATUS                      PORTS     NAMES
3f831a57b7cc   nginx           "/docker-entrypoint.…"   About a minute ago   Up About a minute           80/tcp    keen_darwin
```

是的!我们也得到了第一个问题的答案。从上面的输出中可以看出，它似乎是在监听80端口。

让我们把它关闭，然后用_-p_标志重新启动，让我们的浏览器访问它。

```bash
$ docker container stop keen_darwin
$ docker container rm keen_darwin

$ docker container run -d -p 8080:80 nginx
```

让我们到http://localhost:8080，看看这个应用。看来这个应用显示了错误的信息!让我们直接跳到容器中去，解决这个问题。保持你的浏览器打开，我们不需要为这个修复而关闭容器。我们将在容器中执行bash，标志_-it_将确保我们能与容器进行交互。

```bash
$ docker container ls
CONTAINER ID   IMAGE     COMMAND                  CREATED              STATUS              PORTS                                   NAMES
7edcb36aff08   nginx     "/docker-entrypoint.…"   About a minute ago   Up About a minute   0.0.0.0:8080->80/tcp, :::8080->80/tcp   wonderful_ramanujan

$ docker exec -it wonderful_ramanujan bash
root@7edcb36aff08:/#
```

现在我们已经进入了，我们需要找到有问题的文件并替换它。快速的谷歌告诉我们这个文件本身是_/usr/share/nginx/html/index.html_。

让我们移动到该目录并删除该文件

```bash
root@7edcb36aff08:/# cd /usr/share/nginx/html/
root@7edcb36aff08:/# rm index.html
```

现在，如果我们去http://localhost:8080/，我们知道我们删除了正确的文件。该页面显示404。让我们用一个包含正确内容的文件来替换它。

```bash
root@7edcb36aff08:/# echo "Hello, exec!" > index.html
```

刷新页面，我们的信息就显示出来了!现在我们知道exec是如何被用来与容器交互的。记住，当容器被删除时，所有的变化都会丢失。为了保留这些变化，你必须使用_commit_，就像我们在[上一节](https://fullstackopen.com/en/part12/introduction_to_containers#other-docker-commands)中所做的那样。

<div class="tasks">

### Exercise 12.8.

#### Exercise 12.8: Mongo command-line interface

> 使用_script_来记录你所做的事情，将文件保存为script-answers/exercise12_8.txt

当前面练习中的MongoDB在运行时，用mongo命令行界面（CLI）访问该数据库。你可以用docker exec来做。然后用CLI添加一个新的todo。

在容器内打开CLI的命令是_mongo_。

mongo CLI将需要用户名和密码标志来正确认证。标志_-u root -p example_应该可以，这些值来自docker-compose.dev.yml。

* 第一步：运行MongoDB

* 第2步：使用docker exec来进入容器内部

* 第3步：打开mongo cli。

当你连接到mongo cli，你可以要求它显示里面的dbs。

```bash
> show dbs
admin         0.000GB
config         0.000GB
local         0.000GB
the_database  0.000GB
```

要访问正确的数据库。

```bash
> use the_database
```

最后要找出数据库的集合。

```bash
> show collections
todos
```

我们现在可以访问这些集合中的数据。

```bash
> db.todos.find({})
{ "_id" : ObjectId("611e54b688ddbb7e84d3c46b"), "text" : "Write code", "done" : true }
{ "_id" : ObjectId("611e54b688ddbb7e84d3c46c"), "text" : "Learn about containers", "done" : false }
```

插入一个新的todo，内容为"增加我的工具带中的工具数量"，完成状态为假。请参考[文档](https://docs.mongodb.com/v4.4/reference/method/db.collection.insertOne/#mongodb-method-db.collection.insertOne)以了解如何增加。

确保你在Express应用中和从Mongo CLI查询时都能看到这个新的todo。

</div>

### Redis

[Redis](https://redis.io/)是一个[key-value](https://redis.com/nosql/key-value-databases/)数据库。与MongoDB相比，存储在键值存储中的数据结构较少，例如没有集合或表，它只包含一些数据，可以根据附加在数据上的<i>key</i>（<i>value</i>）来获取。

默认情况下，Redis在内存中工作，这意味着它不会持久性地存储数据。

Redis的一个很好的用例是把它作为一个<i>缓存</i>。缓存通常被用来存储数据，否则获取和保存数据的速度会很慢，直到它不再有效。在缓存失效后，你会再次获取数据并将其存储在缓存中。

Redis与容器毫无关系。但既然我们已经能够在你的应用中添加<i>任何</i>第三方服务，为什么不了解一个新的服务呢。

<div class="tasks">

### Exercises 12.9. - 12.11.

#### Exercise 12.9: Set up Redis for the project

Express服务器已经被配置为使用Redis，它只缺少*REDIS_URL*环境变量。应用将使用该环境变量来连接到Redis。阅读[Docker Hub的Redis页面](https://hub.docker.com/_/redis)，将Redis添加到<i>todo-app/todo-backend/docker-compose.dev.yml</i>中，在mongo之后定义另一个服务。

```yml
services:
  mongo:
    ...
  redis:
    ???
```

由于Docker Hub页面没有所有的信息，我们可以用谷歌来帮助我们。通过这样做可以找到Redis的默认端口。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/redis_port_by_google.png)

除非我们尝试，否则我们不会知道这个配置是否有效。应用不会自己开始使用Redis，这将在下一个练习中发生。

一旦Redis被配置并启动，重新启动后端并给它一个<i>REDIS\_URL</i>，其形式为<i>redis://host:port</i>。

```bash
$ REDIS_URL=insert-redis-url-here MONGO_URL=mongodb://localhost:3456/the_database npm run dev
```

你现在可以通过在Express服务器上添加以下一行来测试该配置

```js
const redis = require('../redis')
```

到Express服务器上，例如，在文件<i>routes/index.js</i>中。如果没有发生什么，说明配置是正确的。如果没有，服务器就会崩溃。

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

#### Exercise 12.10:

该项目已经安装了[https://www.npmjs.com/package/redis](https://www.npmjs.com/package/redis)和两个 " promise  "的函数--getAsync和setAsync。

- setAsync函数接收键和值，用键来存储值。

- getAsync函数接收键并在一个 promise 中返回值。

实现一个todo计数器，将创建的todos的数量保存到Redis。

- 第1步：每当发送一个添加todo的请求时，将计数器增量为1。

- 第2步：创建一个GET /statistics端点，在那里你可以询问使用情况元数据。其格式应该是以下JSON。

```json
{
  "added_todos": 0,
}
```

#### Exercise 12.11:

> 使用_script_来记录你所做的，将文件保存为script-answers/exercise12_11.txt

如果应用的行为不符合预期，直接访问数据库可能有利于准确定位问题。让我们试试如何使用[redis-cli](https://redis.io/topics/rediscli)来访问数据库。

- 用_docker exec_进入redis容器，打开redis-cli。

- 用_[KEYS *](https://redis.io/commands/keys)_找到你使用的键。

- 用[GET](https://redis.io/commands/get)命令检查该键的值

- 将计数器的值设为9001，从[这里](https://redis.io/commands/)找到正确的命令

- 通过刷新页面，确保新的值能够发挥作用 http://localhost:3000/statistics

- 用postman创建一个新的todo，并从redis-cli中确保计数器有相应的增加。

- 从cli中删除键，并确保当新的todos被添加时计数器工作。

</div>

### Persisting data with Redis

在上一节中提到，<i>默认情况下</i>Redis并不持久化数据。然而，持久化是很容易切换的。我们只需要按照[Docker hub page](https://hub.docker.com/_/redis)的指示，用一个不同的命令来启动Redis。

```yml
services:
  redis:
    # Everything else
    command: ['redis-server', '--appendonly', 'yes'] # Overwrite the CMD
    volumes: # Declare the volume
      - ./redis_data:/data
```

数据现在将被持久化到主机的<i>redis_data</i>目录。

记得将该目录添加到.gitignore!

#### Other functionality of Redis

除了对键和值的GET、SET和DEL操作外，Redis还可以做很多事情。例如，它可以自动过期键，当Redis被用作缓存时，这是一个非常有用的功能。

Redis也可以用来实现所谓的[发布-订阅](https://en.wikipedia.org/wiki/Publish%E2%80%93subscribe_pattern)(或PubSub)模式，这是一种分布式应用的异步通信机制。在这种情况下，Redis作为两个或多个应用之间的<i>消息代理</i>工作。一些应用通过向Redis发送消息来<i>发布</i>消息，当消息到达时，Redis会通知已经<i>订阅</i>这些消息的各方。

<div class="tasks">

### Exercise 12.12.

#### Exercise 12.12: Persisting data in Redis

检查数据是否默认不被持久化：在运行_docker-compose -f docker-compose.dev.yml down_和_docker-compose -f docker-compose.dev.yml up_之后，计数器值被重置为0。

然后为Redis数据创建一个卷（通过modifying <i>todo-app/todo-backend/docker-compose.dev.yml </i>），并确保数据在运行_docker-compose -f docker-compose.dev.yml down_和_docker-compose -f docker-compose.dev.yml up_之后仍然存在。

</div>
