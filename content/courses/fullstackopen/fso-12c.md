> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

### React in container

接下来让我们创建一个React应用并进行容器化。让我们选择npm作为软件包管理器，尽管create-react-app默认为yarn。

```
$ npx create-react-app hello-front --use-npm
  ...

  Happy hacking!
```

create-react-app已经为我们安装了所有的依赖项，所以我们不需要在这里运行npm install。

下一步是将JavaScript代码和CSS，变成可生产的静态文件。create-react-app已经有_build_作为一个npm脚本，所以让我们使用它。

```
$ npm run build
  ...

  Creating an optimized production build...
  ...
  The build folder is ready to be deployed.
  ...
```

很好!最后一步是想出一个办法，使用服务器来提供静态文件。正如你所知，我们可以使用[express.static](https://expressjs.com/en/starter/static-files.html)和Express服务器来提供静态文件。我将把这个问题留给你在家里做练习。相反，我们将继续写我们的Docker文件。

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci

RUN npm run build
```

这看起来是对的。让我们来构建它，看看我们是否在正确的轨道上。我们的目标是让构建成功而不出错。然后我们将使用bash检查容器内部，看看文件是否在那里。

```bash
$ docker build . -t hello-front
  [+] Building 172.4s (10/10) FINISHED

$ docker run -it hello-front bash

root@98fa9483ee85:/usr/src/app# ls
  Dockerfile  README.md  build  node_modules  package-lock.json  package.json  public  src

root@98fa9483ee85:/usr/src/app# ls build/
  asset-manifest.json  favicon.ico  index.html  logo192.png  logo512.png  manifest.json  robots.txt  static
```

既然我们在容器中已经有了Node，那么为静态文件提供服务的一个有效选项是[service](https://www.npmjs.com/package/serve)。让我们试着安装serve，并在容器内提供静态文件。

```bash
root@98fa9483ee85:/usr/src/app# npm install -g serve

  added 88 packages, and audited 89 packages in 6s

root@98fa9483ee85:/usr/src/app# serve build

   ┌───────────────────────────────────┐
   │                                   │
   │   Serving!                        │
   │                                   │
   │   Local:  http://localhost:5000   │
   │                                   │
   └───────────────────────────────────┘

```

太好了!让我们用ctrl+c退出，然后把这些添加到我们的Docker文件中。

服务的安装在Docker文件中变成了一个RUN。这样，在构建过程中就可以安装这个依赖关系。到serve构建目录的命令将成为启动容器的命令。

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci

RUN npm run build

RUN npm install -g serve # highlight-line

CMD ["serve", "build"] # highlight-line
```

我们的CMD现在包括方括号，因此我们现在使用了所谓的CMD的<i>exec形式</i>。实际上，CMD有**三种**不同的形式，其中exec形式是首选。阅读[文档](https://docs.docker.com/engine/reference/builder/#cmd)获取更多信息。

当我们现在用_docker build构建镜像。-t hello-front_并使用_docker run -p 5000:3000 hello-front_运行它，应用将在http://localhost:5000 

### Using multiple stages

虽然服务是一个<i>有效的</i>选项，我们可以做得更好。一个好的目标是创建Docker镜像，使其不包含任何无关的东西。有了最小数量的依赖，镜像就不太可能随着时间的推移而损坏或变得脆弱。

[多阶段构建](https://docs.docker.com/develop/develop-images/multistage-build/)是为将构建过程分成许多独立的阶段而设计的，在这些阶段中可以限制镜像文件的哪些部分被移动。这为限制图像的大小提供了可能，因为并非所有的构建副产品都是所产生的图像所必需的。较小的图像在上传和下载时更快，它们有助于减少你的软件可能存在的漏洞数量。

对于多阶段构建，像[Nginx](https://en.wikipedia.org/wiki/Nginx)这样久经考验的解决方案可以用来提供静态文件，而不会有很多麻烦。Docker Hub [Nginx的页面](https://hub.docker.com/_/nginx)告诉我们打开端口和 "托管一些简单的静态内容 "所需的信息。

让我们使用之前的Docker文件，但改变FROM以包括舞台的名称。

```Dockerfile
# The first FROM is now a stage called build-stage
FROM node:16 AS build-stage # highlight-line

WORKDIR /usr/src/app

COPY . .

RUN npm ci

RUN npm run build

# This is a new stage, everything before this is gone, except the files we want to COPY
FROM nginx:1.20-alpine # highlight-line

# COPY the directory build from build-stage to /usr/share/nginx/html
# The target location here was found from the docker hub page
COPY --from=build-stage /usr/src/app/build /usr/share/nginx/html # highlight-line
```

我们还声明了<i>另一个阶段</i>，其中只移动了第一阶段的相关文件（<i>build</i>目录，包含静态内容）。

在我们再次构建之后，图像就可以为静态内容提供服务了。Nginx的默认端口将是80，所以像_-p 8000:80_这样的端口也可以工作，所以运行命令的参数需要改变一下。

多阶段构建还包括一些内部优化，可能会影响你的构建。举个例子，多阶段构建会跳过那些不使用的阶段。如果我们想用一个阶段来代替构建管道的一部分，比如测试或通知，我们必须把**一些**数据传递给下面的阶段。在某些情况下，这是合理的：把测试阶段的代码复制到构建阶段。这可以确保你正在构建经过测试的代码。

<div class="tasks">

### Exercises 12.13 - 12.14.

#### Exercise 12.13: Todo application frontend

最后，我们到了todo-frontend。查看todo-app/todo-frontend并阅读README。

先在容器外运行前端，确保它能与后端一起工作。

通过创建<i>todo-app/todo-frontend/Dockerfile</i>来容器化应用，并使用[ENV](https://docs.docker.com/engine/reference/builder/#env)指令将*REACT\_APP\_BACKEND\_URL*传递给应用并与后端一起运行。后端应该仍然在容器外运行。请注意，你需要在构建前端之前设置*REACT\_APP\_BACKEND\_URL*，否则它就不会在代码中被定义!

#### Exercise 12.14: Testing during the build process

利用多阶段构建的一个有趣的可能性是为[测试](https://docs.docker.com/language/nodejs/run-tests/)使用一个单独的构建阶段。如果测试阶段失败，整个构建过程也会失败。请注意，将<i>所有的测试</i>在构建镜像的过程中完成可能不是最好的主意，但可能有<i>一些</i>与容器化相关的测试，这可能是一个好主意。

提取一个代表单一todo的组件<i>Todo</i>。为新的组件写一个测试，并在构建过程中添加运行测试。

用_CI=true npm test_运行测试，否则come-react-app会开始观察变化，你的管道会被卡住。

如果你想这样做，你可以为测试添加一个新的构建阶段。如果你这样做，记得再读一遍练习12.13前的最后一段话

</div>

### Development in containers

让我们把整个todo应用的开发转移到一个容器中。有几个原因可以说明你为什么要这样做。

- 保持开发和生产环境的相似性，以避免只出现在生产环境中的bug

- 避免开发人员和他们的个人环境之间的差异导致应用开发的困难

- 通过让新的团队成员安装容器运行时间来帮助他们跳入，而不要求其他。

这些都是很好的理由。权衡之下，我们可能会遇到一些非常规的行为，当我们没有像我们习惯的那样运行应用。我们至少需要做两件事来把应用移到一个容器中。

- 以开发模式启动应用

- 用VSCode访问文件

让我们从前端开始。由于Dockerfile将与生产的Dockerfile有很大的不同，让我们创建一个新的，叫做<i>dev.Dockerfile</i>。

在开发模式下启动create-react-app应该很容易。让我们从下面开始。

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

# Change npm ci to npm install since we are going to be in development mode
RUN npm install

# npm start is the command to start the application in development mode
CMD ["npm", "start"]
```

在构建过程中，标志_-f_将被用来告诉使用哪个文件，否则它将默认为Dockerfile，所以_docker build -f ./dev.Dockerfile -t hello-front-dev ._ 将构建镜像。create-react-app将在3000端口提供服务，所以你可以通过运行一个发布了该端口的容器来测试它是否工作。

第二个任务，用VSCode访问文件，还没有完成。至少有两种方法可以做到这一点。

- [Visual Studio Code Remote - Containers extension](https://code.visualstudio.com/docs/remote/containers)

- 卷，与我们用数据库保存数据的方法相同

让我们来看看后者，因为它也可以在其他编辑器中使用。让我们用标志_-v_做一次试运行，如果成功了，那么我们就把配置移到docker-compose文件中。为了使用_-v_，我们将需要告诉它当前的目录。命令_pwd_应该为你输出当前目录的路径。在你的命令行中用_echo $(pwd)_试试。我们可以用它作为_-v_的左侧，将当前目录映射到容器的内部，或者你可以使用完整的目录路径。

```bash
$ docker run -p 3000:3000 -v "$(pwd):/usr/src/app/" hello-front-dev

  Compiled successfully!

  You can now view hello-front in the browser.
```

现在我们可以编辑文件<i>src/App.js</i>，并且这些变化应该被热加载到浏览器上!

接下来，让我们把配置移到<i>docker-compose.yml</i>。这个文件也应该在项目的根目录下。

```yml
services:
  app:
    image: hello-front-dev
    build:
      context: . # The context will pick this directory as the "build context"
      dockerfile: dev.Dockerfile # This will simply tell which dockerfile to read
    volumes:
      - ./:/usr/src/app # The path can be relative, so ./ is enough to say "the same location as the docker-compose.yml"
    ports:
      - 3000:3000
    container_name: hello-front-dev # This will name the container hello-front-dev
```

有了这个配置，_docker-compose up_可以在开发模式下运行应用。你甚至不需要安装Node来开发它!

对于这样的开发设置来说，安装新的依赖项是一个令人头痛的问题。其中一个更好的选择是将新的依赖关系安装在**容器内**。因此，你必须在运行中的容器中进行安装，例如：_docker exec hello-front-dev npm install axios_，或者将其添加到package.json中并再次运行_docker build_，而不是做例如_npm install axios。

<div class="tasks">

### Exercise 12.15

#### Exercise 12.15: Set up a frontend development environment

创建<i>todo-frontend/docker-compose.dev.yml</i>并使用卷来启用todo-frontend的开发，而它正在<i>容器内</i>运行。

</div>

### Communication between containers in a Docker network

docker-compose工具在容器之间建立了一个网络，并包括一个DNS来轻松连接两个容器。让我们在docker-compose中添加一个新的服务，我们将看到网络和DNS是如何工作的。

[Busybox](https://www.busybox.net/)是一个小的可执行文件，包含了你可能需要的多种工具。它被称为 "嵌入式Linux的瑞士军刀"，而我们绝对可以利用它来发挥我们的优势。

Busybox可以帮助我们调试我们的配置。因此，如果你在本节后面的练习中迷失了方向，你应该用Busybox来找出哪些工作和哪些不工作。让我们用它来探索刚才所说的内容。容器是在一个网络内，你可以很容易地在它们之间进行连接。通过改变<i>docker-compose.yml</i>，可以将Busybox加入到这个组合中。

```yml
services:
  app:
    image: hello-front-dev
    build:
      context: .
      dockerfile: dev.Dockerfile
    volumes:
      - ./:/usr/src/app
    ports:
      - 3000:3000
    container_name: hello-front-dev
  debug-helper: # highlight-line
    image: busybox # highlight-line
```

Busybox容器不会有任何进程在里面运行，这样我们就可以在里面_exec_。正因为如此，_docker-compose up_的输出也会像这样。

```bash
$ docker-compose up
  Pulling debug-helper (busybox:)...
  latest: Pulling from library/busybox
  8ec32b265e94: Pull complete
  Digest: sha256:b37dd066f59a4961024cf4bed74cae5e68ac26b48807292bd12198afa3ecb778
  Status: Downloaded newer image for busybox:latest
  Starting hello-front-dev          ... done
  Creating react-app_debug-helper_1 ... done
  Attaching to react-app_debug-helper_1, hello-front-dev
  react-app_debug-helper_1 exited with code 0

  hello-front-dev |
  hello-front-dev | > react-app@0.1.0 start
  hello-front-dev | > react-scripts start
```

这是预期的，因为它只是一个工具箱。让我们用它来向hello-front-dev发送一个请求，看看DNS是如何工作的。当hello-front-dev运行时，我们可以用[wget](https://en.wikipedia.org/wiki/Wget)进行请求，因为它是Busybox中的一个工具，可以从debug-helper向hello-front-dev发送请求。

使用Docker Compose，我们可以使用_docker-compose run SERVICE COMMAND_来运行一个具有特定命令的服务。命令wget需要标志_-O_与_-_来输出响应到stdout。

```bash
$ docker-compose run debug-helper wget -O - http://app:3000

  Creating react-app_debug-helper_run ... done
  Connecting to hello-front-dev:3000 (172.26.0.2:3000)
  writing to stdout
  <!DOCTYPE html>
  <html lang="en">
    <head>
      <meta charset="utf-8" />
      ...
```

这里的URL是有趣的部分。我们只是说要连接到服务<i>hello-front-dev</i>和该端口3000。<i>hello-front-dev</i>是容器的名字，这是我们在docker-compose文件中用*container/name*给出的。而使用的端口是应用在该容器中可用的端口。该端口不需要发布，因为同一网络中的其他服务也能连接到它。docker-compose文件中的 "端口 "只用于外部访问。

让我们改变<i>docker-compose.yml</i>中的端口配置来强调这一点。

```yml
services:
  app:
    image: hello-front-dev
    build:
      context: .
      dockerfile: dev.Dockerfile
    volumes:
      - ./:/usr/src/app
    ports:
      - 3210:3000 # highlight-line
    container_name: hello-front-dev
  debug-helper:
    image: busybox
```

随着_docker-compose up_，应用在<i>主机</i>的<http://localhost:3210>中可用，但仍然_docker-compose run debug-helper wget -O - http://app:3000_ 工作，因为端口在docker网络内仍然是3000。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/busybox_networking_drawio.png)

如上图所示，_docker-compose run_要求debug-helper在网络内发送请求。而主机中的浏览器则从网络外发送请求。

现在你知道在<i>docker-compose.yml</i>中找到其他服务是多么容易，而且我们没有什么要调试的，我们可以删除debug-helper，并在我们的<i>docker-compose.yml</i>中把端口恢复到3000：3000。

<div class="tasks">

### Exercise 12.16

#### Exercise 12.16: Run todo-backend in a development container

使用卷轴和Nodemon来实现todo应用后端的开发，而它是在<i>容器内</i>运行。创建一个<i>todo-backend/dev.Dockerfile</i>并编辑<i>todo-backend/docker-compose.dev.yml</i>。

你还需要重新考虑后端和MongoDB/Redis之间的连接。值得庆幸的是docker-compose可以包括环境变量，这些变量将被传递给应用。

```yaml
services:
  server:
    image: ...
    volumes:
      - ...
    ports:
      - ...
    environment:
      - REDIS_URL=...
      - MONGO_URL=...
```

URLs（localhost）是故意弄错的，你将需要设置正确的值。记住<i>一直看控制台发生了什么</i>。如果事情搞砸了，错误信息会暗示什么地方可能被破坏。

这是一张可能有帮助的图片，说明了docker网络中的连接。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/ex_12_15_backend_drawio.png)

</div>

### Communications between containers in a more ambitious environment

接下来，我们将在我们的docker-compose.yml中添加一个[反向代理](https://en.wikipedia.org/wiki/Reverse_proxy)。根据维基百科的说法

> <i>反向代理是一种代理服务器，它代表客户从一个或多个服务器中检索资源。这些资源然后被返回给客户，看起来就像它们来自反向代理服务器本身。</i>

所以在我们的案例中，反向代理将是我们应用的单一入口点，而最终的目标是将React前端和Express后端都设置在反向代理后面。

反向代理的实现有多种不同的选择，如Traefik、Caddy、Nginx和Apache（按初始版本从新到旧排序）。

我们的选择是[Nginx](https://hub.docker.com/_/nginx)。

现在让我们把<i>hello-frontend</i>放在反向代理后面。

在项目根目录下创建一个文件<i>nginx.conf</i>，以下列模板为起点。我们将需要做一些小的编辑以使我们的应用运行。

```bash
# events is required, but defaults are ok
events { }

# A http server, listening at port 80
http {
  server {
    listen 80;

    # Requests starting with root (/) are handled
    location / {
      # The following 3 lines are required for the hot loading to work (websocket).
      proxy_http_version 1.1;
      proxy_set_header Upgrade $http_upgrade;
      proxy_set_header Connection 'upgrade';

      # Requests are directed to http://localhost:3000
      proxy_pass http://localhost:3000;
    }
  }
}
```

接下来，在<i>docker-compose.yml</i>文件中创建一个Nginx服务。按照Docker Hub页面的指示添加一个卷，右边是_:/etc/nginx/nginx.conf:ro_，最后的ro声明该卷将是<i>只读的</i>。

```yml
services:
  app:
    # ...
  nginx:
    image: nginx:1.20.1
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    ports:
      - 8080:80
    container_name: reverse-proxy
    depends_on:
      - app # wait for the frontend container to be started
```

添加了这个，我们可以运行_docker-compose up_，看看会发生什么。

```bash
$ docker container ls
CONTAINER ID   IMAGE             COMMAND                  CREATED         STATUS         PORTS                                       NAMES
a02ae58f3e8d   nginx:1.20.1      "/docker-entrypoint.…"   4 minutes ago   Up 4 minutes   0.0.0.0:8080->80/tcp, :::8080->80/tcp       reverse-proxy
5ee0284566b4   hello-front-dev   "docker-entrypoint.s…"   4 minutes ago   Up 4 minutes   0.0.0.0:3000->3000/tcp, :::3000->3000/tcp   hello-front-dev
```

连接到http://localhost:8080 将导致一个看起来很熟悉的页面，状态为502。

这是因为将请求指向 http://localhost:3000 没有任何结果，因为Nginx容器没有在3000端口运行的应用。根据定义，localhost指的是当前用于访问的计算机。对于容器来说，localhost对每个容器都是唯一的，导致容器本身。

让我们通过进入Nginx容器内部，用curl向应用本身发送一个请求来测试一下。在我们的用法中，curl类似于wget，但不需要任何标志。

```bash
$ docker exec -it reverse-proxy bash

root@374f9e62bfa8:/# curl http://localhost:80
  <html>
  <head><title>502 Bad Gateway</title></head>
  ...
```

为了帮助我们，当我们运行_docker-compose up_时，docker-compose设置了一个网络。它还将<i>docker-compose.yml</i>中的所有容器添加到网络中。一个DNS确保我们可以找到另一个容器。容器被赋予两个名字：服务名和容器名。

由于我们在容器内，我们也可以测试DNS!让我们把服务名（app）在3000端口上卷起来

```html
root@374f9e62bfa8:/# curl http://app:3000
  <!DOCTYPE html>
  <html lang="en">
    <head>
    ...
    <meta
      name="description"
      content="Web site created using create-react-app"
    />
    ...
```

就是这样!让我们把nginx.conf中的proxy_pass地址换成这个。

如果你仍然遇到502，请确保create-react-app已经被构建。你可以从_docker-compose up_读取日志输出。

还有一件事：我们在配置中添加了一个选项[depend_on](https://docs.docker.com/compose/compose-file/compose-file-v3/#depends_on)，确保_nginx_容器在前端容器_app_被盯上之前不会被启动。

```bash
services:
  app:
    # ...
  nginx:
    image: nginx:1.20.1
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    ports:
      - 8080:80
    container_name: reverse-proxy
    depends_on: // highlight-line
      - app // highlight-line
```

如果我们不使用<i>depends\_on</i>强制执行启动顺序，Nginx有可能在启动时失败，因为它试图重新爱护配置文件中提到的所有DNS名称。

```bash
http {
  server {
    listen 80;

    location / {
      proxy_http_version 1.1;
      proxy_set_header Upgrade $http_upgrade;
      proxy_set_header Connection 'upgrade';

      proxy_pass http://app:3000; // highlight-line
    }
  }
}
```

注意，<i>depends\_on</i>并不保证被依赖的容器中的服务已经准备好了，它只是确保该容器已经被启动（并且相应的条目被添加到DNS中）。如果一个服务需要等待另一个服务在启动前做好准备，应该使用[其他解决方案](https://docs.docker.com/compose/startup-order/)。

<div class="tasks">

### Exercises 12.17. - 12.19.

#### Exercise 12.17: Set up an Nginx reverse proxy server in front of todo-frontend

我们要把nginx服务器放在todo-frontend和todo-backend的前面。让我们开始创建一个新的docker-compose文件<i>todo-app/docker-compose.dev.yml</i>和<i>todo-app/nginx.conf</i>。

```bash
todo-app
├── todo-frontend
├── todo-backend
├── nginx.conf // highlight-line
└── docker-compose.dev.yml // highlight-line
```

在<i>todo-app/todo-frontend/dev.Dockerfile</i>中加入用<i>todo-app/docker-compose.dev.yml</i>构建的服务nginx和todo-frontend。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/ex_12_16_nginx_front.png)

#### Exercise 12.18: Configure the Nginx server to be in front of todo-backend

在开发模式下将服务todo-backend添加到docker-compose文件<i>todo-app/docker-compose.dev.yml</i>。

在<i>nginx.conf</i>中添加一个新的位置，以便对_/api_的请求被代理到后端。类似这样的东西应该能起到作用。

```conf
  server {
    listen 80;

    # Requests starting with root (/) are handled
    location / {
      # The following 3 lines are required for the hot loading to work (websocket).
      proxy_http_version 1.1;
      proxy_set_header Upgrade $http_upgrade;
      proxy_set_header Connection 'upgrade';

      # Requests are directed to http://localhost:3000
      proxy_pass http://localhost:3000;
    }

    # Requests starting with /api/ are handled
    location /api/ {
      ...
    }
  }
```

*proxy/_pass*指令有一个有趣的功能，就是尾部的斜线。由于我们使用路径_/api_来定位，但后端应用只回答路径_/_或_/todos_，我们希望将_/api_从请求中删除。换句话说，即使浏览器会向_/api/todos/1_发送一个GET请求，我们也希望Nginx能将请求代理到_/todos/1_。为此，在*proxy/_pass*的末尾添加一个尾部斜杠_/_到URL中。

这是一个[常见的问题](https://serverfault.com/questions/562756/how-to-remove-the-path-with-an-nginx-proxy-pass)

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/nginx_trailing_slash_stackoverflow.png)

这说明了我们正在寻找的东西，如果你有麻烦，可能会有帮助。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/ex_12_17_nginx_back.png)

#### Exercise 12.19: Connect the services, todo-frontend with todo-backend

> 在这个练习中，提交整个开发环境，包括Express和React应用，Dockerfiles和docker-compose.yml。

确保todo-frontend与todo-backend一起工作。这将需要改变*REACT\_APP\_BACKEND\_URL*环境变量。

如果你在之前的练习中已经得到了这个工作，你可以跳过这个。

确保开发环境现在是全功能的，也就是说。

- todo应用的所有功能都可以使用

- 你可以编辑源文件<i>和</i>，如果是前端，通过热重载，如果是后端，通过重载应用，这些变化就会生效。

</div>

### Tools for Production

容器是在开发中使用的有趣工具，但它们的最佳使用情况是在生产环境中。有很多比docker-compose更强大的工具可以在生产中运行容器。

像[Kubernetes](https://kubernetes.io/)这样的重量级容器编排工具使我们能够在一个全新的水平上管理容器。这些工具隐藏了物理机器，让我们这些开发者少担心基础设施。

如果你有兴趣更深入地了解容器，请参加[DevOps with Docker](https://devopswithdocker.com)课程，你可以在高级的5学分[DevOps with Kubernetes](https://devopswithkubernetes.com)课程中找到更多关于Kubernetes的信息。你现在应该具备完成这两门课程的技能了!

<div class="tasks">

### Exercises 12.20.-12.22.
#### Exercise 12.20:

创建一个带有所有服务、Nginx、todo-backend、todo-frontend、MongoDB和Redis的生产<i>todo-app/docker-compose.yml</i>。使用Dockerfiles而不是<i>dev.Dockerfiles</i>，并确保以生产模式启动应用。

请使用以下结构进行练习。

```bash
todo-app
├── todo-frontend
├── todo-backend
├── nginx.conf
├── docker-compose.dev.yml
└── docker-compose.yml // highlight-line
```

#### Exercise 12.21:

为你在课程中或空闲时间创建的一个<i>你自己的</i>全栈应用创建一个类似的容器化开发环境。你应该在你提交的仓库中对该应用进行如下结构设计。

```bash
└── my-app
    ├── frontend
    |    └── dev.Dockerfile
    ├── backend
    |    └── dev.Dockerfile
    └── docker-compose.dev.yml
```

#### Exercise 12.22:

通过创建你自己的全栈应用的容器化<i>生产设置</i>来完成这一部分。

在你提交的仓库中的应用的结构如下。

```bash
└── my-app
    ├── frontend
    |    ├── dev.Dockerfile
    |    └── Dockerfile
    ├── backend
    |    └── dev.Dockerfile
    |    └── Dockerfile
    ├── docker-compose.dev.yml
    └── docker-compose.yml
```
### Submitting exercises and getting the credits

这是本章节的最后一个练习。现在是时候将你的代码推送到GitHub，并将你所有完成的练习标记到[练习提交系统](https://fullstackopen.com/zh/new-platform/)。

这一部分的练习就像前面几部分一样提交，但与第0到7部分不同的是，提交到一个自己的[课程实例](https://fullstackopen.com/zh/new-platform/)。记住，你必须完成<i>所有的练习</i>，才能通过这部分的考试!

一旦你完成了练习并想获得学分，请通过练习提交系统让我们知道你已经完成了该课程。

![Submissions](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/21.png)

注意，"在Moodle中完成的考试 "说明是指[全栈开放课程的考试](https://fullstackopen.com/en/part0/general_info#sign-up-for-the-exam)，在你从这部分获得学分之前，必须完成考试。

**注意**你需要对相应的课程部分进行注册，以获得注册的学分，更多信息见[这里](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

你可以通过点击其中一个标志图标下载完成这部分的证书。旗帜图标与证书的语言相对应。

</div>

</div>
