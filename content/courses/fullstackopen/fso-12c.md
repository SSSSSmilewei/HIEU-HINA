> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

### 容器中的 React

接下来我们创建一个 React 应用并把它容器化。虽然 create-react-app 默认使用 yarn，我们还是选择 npm 作为包管理器。

```
$ npx create-react-app hello-front --use-npm
  ...

  Happy hacking!
```

create-react-app 已经替我们安装了所有依赖，所以这里不需要运行 npm install。

下一步是把 JavaScript 代码和 CSS 变成可用于生产环境的静态文件。create-react-app 已经提供了 _build_ 这个 npm 脚本，我们就用它：

```
$ npm run build
  ...

  Creating an optimized production build...
  ...
  The build folder is ready to be deployed.
  ...
```

很好！最后一步是想办法用服务器提供这些静态文件。你可能知道，可以在 Express 服务器上用 [express.static](https://expressjs.com/en/starter/static-files.html) 提供静态文件。这个就留给你回家练习了。这里我们直接开始编写 Dockerfile：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci

RUN npm run build
```

看起来差不多了。我们构建一下，看看方向对不对。目标是让构建无错误地成功，然后用 bash 进入容器内部检查文件是否存在。

```bash
$ docker build . -t hello-front
  [+] Building 172.4s (10/10) FINISHED 

$ docker run -it hello-front bash

root@98fa9483ee85:/usr/src/app# ls
  Dockerfile  README.md  build  node_modules  package-lock.json  package.json  public  src

root@98fa9483ee85:/usr/src/app# ls build/
  asset-manifest.json  favicon.ico  index.html  logo192.png  logo512.png  manifest.json  robots.txt  static
```

既然容器里已经有 Node，提供静态文件的一个可行选择是 [serve](https://www.npmjs.com/package/serve)。趁着还在容器里，我们试着安装 serve 并提供静态文件。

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

太好了！按 ctrl+c 然后退出，再把这些内容加到 Dockerfile 里。

安装 serve 这一步在 Dockerfile 中变成一条 RUN 指令，这样依赖会在构建过程中安装。提供 build 目录的命令则成为启动容器的命令：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

RUN npm ci

RUN npm run build

RUN npm install -g serve # highlight-line

CMD ["serve", "build"] # highlight-line
```

现在 CMD 里用了方括号，也就是说我们用上了 CMD 的所谓 <i>exec 形式</i>。CMD 实际上有**三种**不同形式，其中推荐使用 exec 形式。更多信息请阅读[文档](https://docs.docker.com/engine/reference/builder/#cmd)。

现在用 _docker build . -t hello-front_ 构建镜像，再用 _docker run -p 5000:3000 hello-front_ 运行，应用就可以在 http://localhost:5000 访问了。

### 使用多个阶段

serve 是一个<i>可行</i>的选择，但我们可以做得更好。一个好的目标是：制作出的 Docker 镜像不包含任何无关的东西。依赖越少，镜像随时间推移出故障或出现漏洞的可能性就越低。

[多阶段构建](https://docs.docker.com/develop/develop-images/multistage-build/)（multi-stage build）用于把构建过程拆成许多独立的阶段，并可以限定哪些镜像文件在阶段之间传递。这样就能控制镜像的大小，因为并非构建的所有副产物都是最终镜像所需要的。较小的镜像上传和下载更快，也有助于减少软件可能存在的漏洞数量。

借助多阶段构建，可以用 [Nginx](https://en.wikipedia.org/wiki/Nginx) 这样久经考验的方案来提供静态文件，省去很多麻烦。Docker Hub 上的 [Nginx 页面](https://hub.docker.com/_/nginx)告诉我们开放端口和「Hosting some simple static content」所需的信息。

我们沿用前面的 Dockerfile，但修改 FROM，加上阶段的名称：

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

我们还声明了<i>另一个阶段</i>，只把第一阶段中相关的文件（存放静态内容的 <i>build</i> 目录）搬过去。

重新构建之后，镜像就可以提供静态内容了。Nginx 的默认端口是 80，所以类似 _-p 8000:80_ 的写法可行，也就是说 run 命令的参数需要稍作修改。

多阶段构建还包含一些可能影响你构建结果的内部优化。例如，多阶段构建会跳过没有被用到的阶段。如果想用某个阶段替代构建流水线中的一部分（比如测试或通知），就必须向后续阶段传递**一些**数据。在某些情况下这样做是合理的：把代码从测试阶段复制到构建阶段。这能保证你构建的正是经过测试的代码。

<div class="tasks">

### 练习 12.13 - 12.14.

#### 练习 12.13：Todo 应用的前端

终于轮到 todo-frontend 了。查看 todo-app/todo-frontend 并通读其中的 README。

先在容器外运行前端，确认它能与后端配合工作。

创建 <i>todo-app/todo-frontend/Dockerfile</i> 把应用容器化，用 [ENV](https://docs.docker.com/engine/reference/builder/#env) 指令把 *REACT\_APP\_BACKEND\_URL* 传给应用，并让它与后端一起运行。后端仍应在容器外运行。注意，必须在运行/构建前端之前设置好 *REACT\_APP\_BACKEND\_URL*，否则代码中不会有它的定义！

#### 练习 12.14：在构建过程中测试

利用多阶段构建的一种有趣可能是：用单独的构建阶段来做[测试](https://docs.docker.com/language/nodejs/run-tests/)。如果测试阶段失败，整个构建过程也会失败。注意，把<i>所有测试</i>都放到构建镜像时进行未必是最好的主意，但可能有<i>一些</i>与容器化相关的测试适合这样做。

提取一个表示单条待办事项的 <i>Todo</i> 组件。为这个新组件编写测试，并把运行测试加入构建过程。

用 _CI=true npm test_ 运行测试，否则 create-react-app 会开始监视文件变化，你的流水线就会卡住。

如果愿意，可以为测试新增一个构建阶段。这样做的话，记得再读一遍练习 12.13 之前的最后一段！

</div>

### 在容器中开发

我们把整个 todo 应用的开发搬进容器。这么做有几个理由：

- 让开发环境和生产环境保持相似，避免出现只在生产环境中才暴露的 bug
- 避免开发者及其个人环境之间的差异给应用开发带来困难
- 帮助新团队成员快速上手：他们只需安装容器运行时，别的什么都不需要。

这些都是很好的理由。代价是：当我们不再用习惯的方式运行应用时，可能会遇到一些不寻常的行为。要把应用搬进容器，至少需要做两件事：

- 以开发模式启动应用
- 用 VSCode 访问文件

我们从前端开始。由于这个 Dockerfile 与生产环境的 Dockerfile 差别很大，我们新建一个，命名为 <i>dev.Dockerfile</i>。

以开发模式启动 create-react-app 应该很简单。我们从下面的内容开始：

```Dockerfile
FROM node:16

WORKDIR /usr/src/app

COPY . .

# Change npm ci to npm install since we are going to be in development mode
RUN npm install

# npm start is the command to start the application in development mode
CMD ["npm", "start"]
```

构建时用 _-f_ 标志指定使用哪个文件，否则默认使用 Dockerfile。因此 _docker build -f ./dev.Dockerfile -t hello-front-dev ._ 会构建镜像。create-react-app 在 3000 端口提供服务，所以可以运行一个发布了该端口的容器来测试它是否正常。

第二项任务，即用 VSCode 访问文件，还没有完成。至少有两种做法：

- [Visual Studio Code Remote - Containers 扩展](https://code.visualstudio.com/docs/remote/containers)
- 数据卷，也就是我们用来保存数据库数据的那种东西

我们讲后一种，因为它在其他编辑器上也适用。先用 _-v_ 标志试运行一下，如果可行，再把配置移到 docker-compose 文件中。使用 _-v_ 需要告诉它当前目录。命令 _pwd_ 应该会输出当前目录的路径。在命令行里用 _echo $(pwd)_ 试试。可以把它用作 _-v_ 的左侧部分，把当前目录映射到容器内部，也可以写完整的目录路径。

```bash
$ docker run -p 3000:3000 -v "$(pwd):/usr/src/app/" hello-front-dev

  Compiled successfully!

  You can now view hello-front in the browser.
```

现在可以编辑文件 <i>src/App.js</i>，修改应该会热加载到浏览器中！

接下来把配置移到 <i>docker-compose.yml</i> 中。这个文件同样应放在项目根目录：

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

有了这份配置，_docker-compose up_ 就能以开发模式运行应用。开发它甚至不需要安装 Node！

对这样的开发环境来说，安装新依赖是件头疼事。较好的办法之一是在容器**内部**安装新依赖。也就是说，不要直接执行例如 _npm install axios_，而要在运行中的容器里执行，例如 _docker exec hello-front-dev npm install axios_；或者把它写进 package.json，再运行一次 _docker build_。

<div class="tasks">

### 练习 12.15

#### 练习 12.15：搭建前端开发环境

创建 <i>todo-frontend/docker-compose.dev.yml</i>，利用数据卷实现在容器<i>内</i>运行 todo-frontend 的同时进行开发。

</div>

### Docker 网络中容器间的通信

docker-compose 工具会在容器之间建立一个网络，并附带一个 DNS，让两个容器能方便地连接。我们给 docker-compose 添加一个新服务，看看网络和 DNS 是如何工作的。

[Busybox](https://www.busybox.net/) 是一个小巧的可执行程序，内含多种你可能需要的工具。它被称为「嵌入式 Linux 的瑞士军刀」，我们当然可以好好利用它。

Busybox 能帮我们调试配置。所以如果你在本节后面的练习中迷失了方向，就应该用 Busybox 弄清楚哪些部分正常、哪些不正常。我们用它来验证刚才所说的话：容器处于一个网络之中，彼此可以轻松连接。把 <i>docker-compose.yml</i> 改成下面这样，就可以把 Busybox 加进来：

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

Busybox 容器内部不会运行任何进程，所以无法 _exec_ 进去。因此 _docker-compose up_ 的输出会是这样：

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

这是预料之中的，因为它只是一个工具箱。我们用它向 hello-front-dev 发送请求，看看 DNS 如何工作。在 hello-front-dev 运行期间，可以用 [wget](https://en.wikipedia.org/wiki/Wget) 发请求，因为它是 Busybox 自带的工具，我们从 debug-helper 向 hello-front-dev 发送请求。

在 Docker Compose 中，可以用 _docker-compose run SERVICE COMMAND_ 以指定命令运行某个服务。wget 命令需要用 _-O_ 标志加 _-_，才能把响应输出到 stdout：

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

这里值得注意的是 URL。我们只是说连接到服务 <i>hello-front-dev</i> 的 3000 端口。<i>hello-front-dev</i> 是容器的名称，是我们在 docker-compose 文件里用 *container\_name* 指定的。所用端口则是应用在那个容器中对外服务的端口。同一网络中的其他服务要连接它，并不需要发布这个端口。docker-compose 文件中的「ports」只用于外部访问。

我们修改 <i>docker-compose.yml</i> 中的端口配置来突出这一点：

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

执行 _docker-compose up_ 后，应用在<i>宿主机</i>上通过 <http://localhost:3210> 访问，但 _docker-compose run debug-helper wget -O - http://app:3000_ 依然有效，因为在 docker 网络内部端口仍然是 3000。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/busybox_networking_drawio.png)

如上图所示，_docker-compose run_ 让 debug-helper 在网络内部发送请求，而宿主机上的浏览器是从网络外部发送请求。

现在你知道在 <i>docker-compose.yml</i> 中找到其他服务有多容易了。既然没有什么需要调试的，就可以删除 debug-helper，并把 <i>docker-compose.yml</i> 中的端口改回 3000:3000。

<div class="tasks">

### 练习 12.16

#### 练习 12.16：在开发容器中运行 todo-backend

利用数据卷和 Nodemon，实现在容器<i>内</i>运行 todo 应用后端的同时进行开发。创建 <i>todo-backend/dev.Dockerfile</i>，并编辑 <i>todo-backend/docker-compose.dev.yml</i>。

你还需要重新考虑后端与 MongoDB / Redis 之间的连接。好在 docker-compose 可以包含传给应用的环境变量：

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

其中的 URL（localhost）是故意写错的，你需要设置正确的值。记得<i>随时观察控制台里发生了什么</i>。一旦出问题，错误信息会提示哪里可能坏了。

下面这张图展示了 docker 网络内部的连接，或许对你有帮助：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/ex_12_15_backend_drawio.png)

</div>

### 更复杂环境中的容器间通信

接下来，我们在 docker-compose.yml 中添加一个[反向代理](https://en.wikipedia.org/wiki/Reverse_proxy)（reverse proxy）。维基百科的说法是：

> <i>反向代理是一种代理服务器，它代表客户端从一个或多个服务器获取资源。随后这些资源返回给客户端，看上去就像是由反向代理服务器自身发出的。</i>

所以在我们的场景中，反向代理将是应用的唯一入口，最终目标是把 React 前端和 Express 后端都放在反向代理后面。

实现反向代理有多种选择，例如 Traefik、Caddy、Nginx 和 Apache（按首次发布时间从新到旧排列）。

我们选用 [Nginx](https://hub.docker.com/_/nginx)。

现在我们把 <i>hello-frontend</i> 放到反向代理后面。

在项目根目录创建文件 <i>nginx.conf</i>，以下面的模板为起点。要让应用跑起来，还需要做些小修改：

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

接下来，在 <i>docker-compose.yml</i> 文件中创建一个 Nginx 服务。按照 Docker Hub 页面的说明添加一个数据卷，其中右侧部分是 _:/etc/nginx/nginx.conf:ro_，末尾的 ro 声明该数据卷是<i>只读</i>的：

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

加好之后，运行 _docker-compose up_ 看看会发生什么。

```bash
$ docker container ls
CONTAINER ID   IMAGE             COMMAND                  CREATED         STATUS         PORTS                                       NAMES
a02ae58f3e8d   nginx:1.20.1      "/docker-entrypoint.…"   4 minutes ago   Up 4 minutes   0.0.0.0:8080->80/tcp, :::8080->80/tcp       reverse-proxy
5ee0284566b4   hello-front-dev   "docker-entrypoint.s…"   4 minutes ago   Up 4 minutes   0.0.0.0:3000->3000/tcp, :::3000->3000/tcp   hello-front-dev
```

访问 http://localhost:8080 会看到一个熟悉的页面，状态码为 502。

这是因为把请求转发到 http://localhost:3000 哪儿也到不了：Nginx 容器里并没有应用在 3000 端口上运行。按照定义，localhost 指的是发起访问的当前计算机。在容器中，每个容器的 localhost 各不相同，都指向容器自身。

我们进入 Nginx 容器内部，用 curl 向应用本身发送请求，来验证这一点。在我们的用法中 curl 和 wget 类似，但不需要任何标志。

```bash
$ docker exec -it reverse-proxy bash  

root@374f9e62bfa8:/# curl http://localhost:80
  <html>
  <head><title>502 Bad Gateway</title></head>
  ...
```

为了方便我们，运行 _docker-compose up_ 时 docker-compose 建立了一个网络，并把 <i>docker-compose.yml</i> 中的所有容器都加入其中。DNS 保证我们能找到另一个容器。每个容器都有两个名字：服务名和容器名。

既然在容器内部，我们也可以测试一下 DNS！用 curl 访问服务名（app）的 3000 端口。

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

就是它了！把 nginx.conf 中的 proxy_pass 地址换成这个。

如果仍然遇到 502，先确认 create-react-app 已经构建完成。可以查看 _docker-compose up_ 输出的日志。

还有一件事：我们在配置中添加了 [depends_on](https://docs.docker.com/compose/compose-file/compose-file-v3/#depends_on) 选项，确保在前端容器 _app_ 启动之前不会启动 _nginx_ 容器：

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

如果不用 <i>depends\_on</i> 强制启动顺序，Nginx 有可能启动失败，因为它会尝试解析配置文件中引用的所有 DNS 名称：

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

注意，<i>depends\_on</i> 并不保证被依赖容器中的服务已经可以使用，它只保证该容器已经启动（并且相应条目已添加到 DNS）。如果某个服务需要等另一个服务就绪后才能启动，应使用[其他方案](https://docs.docker.com/compose/startup-order/)。

<div class="tasks">

### 练习 12.17. - 12.19.

#### 练习 12.17：在 todo-frontend 前面架设 Nginx 反向代理服务器

我们要把 nginx 服务器同时放在 todo-frontend 和 todo-backend 前面。先新建一个 docker-compose 文件 <i>todo-app/docker-compose.dev.yml</i>，以及 <i>todo-app/nginx.conf</i>。

```bash
todo-app
├── todo-frontend
├── todo-backend
├── nginx.conf // highlight-line
└── docker-compose.dev.yml // highlight-line
```

在 <i>todo-app/docker-compose.dev.yml</i> 中添加 nginx 服务和 todo-frontend 服务，后者用 <i>todo-app/todo-frontend/dev.Dockerfile</i> 构建。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/ex_12_16_nginx_front.png)

#### 练习 12.18：把 Nginx 服务器配置到 todo-backend 前面

在 docker-compose 文件 <i>todo-app/docker-compose.dev.yml</i> 中以开发模式添加 todo-backend 服务。

在 <i>nginx.conf</i> 中添加一个新的 location，把对 _/api_ 的请求代理到后端。类似下面这样应该就行：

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

*proxy\_pass* 指令对末尾斜杠有一个有趣的特性。我们在 location 中使用路径 _/api_，而后端应用只响应路径 _/_ 或 _/todos_，所以希望把 _/api_ 从请求中去掉。换句话说，即使浏览器向 _/api/todos/1_ 发送 GET 请求，我们也希望 Nginx 把请求代理到 _/todos/1_。做法是在 *proxy\_pass* 末尾的 URL 后面加一个斜杠 _/_。

这是一个[常见问题](https://serverfault.com/questions/562756/how-to-remove-the-path-with-an-nginx-proxy-pass)

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/nginx_trailing_slash_stackoverflow.png)

下图说明了我们要达到的效果，遇到困难时或许有帮助：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/12/ex_12_17_nginx_back.png)

#### 练习 12.19：连接服务，让 todo-frontend 与 todo-backend 打通

> 本练习请提交整个开发环境，包括 Express 和 React 两个应用、Dockerfile 以及 docker-compose.yml。

确保 todo-frontend 能与 todo-backend 配合工作。这需要修改环境变量 *REACT\_APP\_BACKEND\_URL*。

如果你在之前的练习中已经做到了，可以跳过本题。

确保开发环境现在功能完全正常，即：

- todo 应用的所有功能都能用
- 你可以编辑源文件，<i>并且</i>修改能够生效：前端通过热重载，后端通过重新加载应用

</div>

### 生产环境工具

容器在开发中用起来很有意思，但最能发挥它价值的场景是生产环境。在生产环境中运行容器，有许多比 docker-compose 更强大的工具。

像 [Kubernetes](https://kubernetes.io/) 这样的重量级容器编排工具，让我们能在一个全新的层次上管理容器。这些工具把物理机器隐藏起来，让开发者可以少为基础设施操心。

如果你有兴趣更深入地学习容器，欢迎参加 [DevOps with Docker](https://devopswithdocker.com) 课程；关于 Kubernetes 的更多内容，可以看 5 学分的进阶课程 [DevOps with Kubernetes](https://devopswithkubernetes.com)。现在你应该已经具备完成这两门课程的能力了！

<div class="tasks">

### 练习 12.20.-12.22.

#### 练习 12.20：

创建生产环境的 <i>todo-app/docker-compose.yml</i>，包含所有服务：Nginx、todo-backend、todo-frontend、MongoDB 和 Redis。使用 Dockerfile 而不是 <i>dev.Dockerfile</i>，并确保以生产模式启动应用。

本练习请使用以下结构：

```bash
todo-app
├── todo-frontend
├── todo-backend
├── nginx.conf
├── docker-compose.dev.yml
└── docker-compose.yml // highlight-line
```

#### 练习 12.21：

为<i>你自己的</i>某个全栈应用（在本课程中或业余时间做的）搭建一个类似的容器化开发环境。提交仓库中的应用应按以下结构组织：

```bash
└── my-app
    ├── frontend
    |    └── dev.Dockerfile
    ├── backend
    |    └── dev.Dockerfile
    └── docker-compose.dev.yml
```

#### 练习 12.22：

为你自己的全栈应用创建容器化的<i>生产环境配置</i>，以此结束本部分。
提交仓库中的应用应按以下结构组织：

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

### 提交练习与领取学分

这是本节的最后一个练习。现在把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-containers)中标记所有已完成的练习。

本部分练习的提交方式和前面各部分一样，但与第 0 到第 7 部分不同，要提交到单独的[课程实例](https://studies.cs.helsinki.fi/stats/courses/fs-containers)。记住，必须完成<i>全部练习</i>才能通过本部分！

当你完成练习并想领取学分时，请通过练习提交系统告诉我们你已经完成了课程：

![提交记录](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/21.png)

**注意**：要让学分登记成功，需要先注册对应的课程部分，详见[这里](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

点击任意一个国旗图标，即可下载本部分的结业证书。国旗图标对应证书的语言。

</div>

</div>
