> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 22 讲：网络编程 II

上一讲结尾的实验暴露了串行服务器的死穴：只要一个客户端连上后不发数据，服务器就阻塞在它的 rio_readlineb() 里，其余客户端全部干等。本讲先给出并发服务器的三种构建方案（每连接一个进程、每连接一个线程、单进程 I/O 多路复用），再讲 Web 的基本协议 HTTP 与教材的示范服务器 Tiny，最后预览代理与调试网络程序的工具箱。

### 为什么需要并发服务器

串行服务器的结构是「接受连接—服务到 EOF—关闭—再接受下一条」。它的正确性没有问题，问题在利用率：网络程序的特点是输入何时到来不可预测，一个执行流绑死一条连接，就等于把整台服务器的时间交给最慢的那个客户端——这就是慢客户端阻塞问题。真实服务器必须做到「多个客户端同时被伺候」。

教科书给出三种构建思路：为每条连接 fork 一个进程；为每条连接创建一个线程；或者只用一个进程，靠 select 轮流伺候全部连接。

| 方案 | 执行流 | 连接间共享状态 | 主要代价 |
| --- | --- | --- | --- |
| 基于进程 | 每连接一个进程 | 无（地址空间隔离） | 进程切换与 fork 开销、IPC 麻烦 |
| 基于线程 | 每连接一个线程 | 全部共享 | 必须同步、易出竞态 |
| I/O 多路复用 | 一个进程伺候全部 | 全部共享 | 代码是显式状态机、单核执行流 |

### 方案一与方案二：进程与线程

基于进程的写法：主进程在 accept() 得到连接描述符后 fork 一个子进程专职服务这条连接，自己马上回去等下一条。核心循环如下（信号处理函数里用 waitpid() 回收子进程，避免僵尸，第 14–15 讲已讲）：

```c
while (1) {
    connfd = accept(listenfd, ...);
    if (fork() == 0) {           /* child serves this client */
        close(listenfd);
        echo(connfd);
        close(connfd);
        exit(0);
    }
    close(connfd);                /* parent closes its copy */
}
```

最容易被忽略又最要命的是两处 close()：fork 之后监听描述符与连接描述符在父、子进程里各有一份拷贝，父进程必须关掉自己的 connfd，子进程必须关掉 listenfd，否则描述符永不释放，文件表项一直被占用，连接也无法真正关闭。规则：fork 之后，父子各自关闭自己用不到的那一份。

基于线程的写法把 fork 换成 pthread_create，省去了复制整个地址空间的代价，但引入共享带来的同步问题：

```c
void *thread(void *vargp) {
    int connfd = *((int *)vargp);
    pthread_detach(pthread_self());
    free(vargp);
    echo(connfd);
    close(connfd);
    return NULL;
}

while (1) {
    int *pconnfd = malloc(sizeof(int));
    *pconnfd = accept(listenfd, ...);
    pthread_create(&tid, NULL, thread, pconnfd);
}
```

注意传参的坑：pthread_create 只收一个 void *，而多个线程会同时启动，绝不能把栈变量 connfd 的地址传过去——栈变量随时被主循环改写，线程间会互踩。惯用法是把描述符装进 malloc 出来的一小块内存传指针，线程取值后立刻 free。线程先 pthread_detach(pthread_self()) 把自己置为分离状态，结束后资源自动回收，主线程不必逐个 join。

### 方案三：I/O 多路复用 select

第三种思路反其道而行：不再为每条连接开执行流，而是让一个执行流同时盯住所有描述符，谁就绪就伺候谁，这就是事件驱动（event-driven）编程。select() 是最基本的接口：程序员把「关心读就绪的描述符」组成一个 fd_set 位图交给内核，select() 阻塞直到其中任一描述符可读，返回时把位图改成「这次谁就绪了」，返回值是就绪个数。配套的宏 FD_ZERO/FD_SET/FD_CLR/FD_ISSET 负责位图的增删查。

事件驱动 echo 服务器的全部状态集中在一个池（pool）结构里：read_set 记录要盯的所有描述符，clientfd 数组记录每条连接的描述符，clientrio 数组给每条连接一个 Rio 缓冲——所谓「每个连接一个缓冲状态」：

```c
typedef struct {                 /* a pool of connected descriptors */
    int maxfd;                   /* largest descriptor in read_set */
    fd_set read_set;             /* all descriptors to watch */
    fd_set ready_set;            /* descriptors ready this round */
    int nready;                  /* count returned by select */
    int maxi;                    /* high-water index into client array */
    int clientfd[FD_SETSIZE];    /* one slot per connected client */
    rio_t clientrio[FD_SETSIZE]; /* one buffer per connected client */
} pool;
```

主循环把「监听描述符」与「所有已连接描述符」都放进读集合，然后统一交给 select：

```c
while (1) {
    pool.ready_set = pool.read_set;
    pool.nready = select(pool.maxfd + 1, &pool.ready_set, NULL, NULL, NULL);

    if (FD_ISSET(listenfd, &pool.ready_set)) {  /* new client arrived */
        connfd = accept(listenfd, ...);
        add_client(connfd, &pool);              /* fill a free slot */
    }

    check_clients(&pool);   /* echo every ready connected descriptor */
}
```

add_client() 在池里找一个空槽记下新连接；check_clients() 扫描全部已连接槽位，凡 FD_ISSET 就绪的就 rio_readlineb() 读一行、rio_writen() 写回一行，读到 EOF 就清空该槽位。这里必须用「读一行回一行」而不是「读到 EOF 一次性回」：单线程只有一份执行流，read 返回多少就回写多少，任何连接随时可能停下来等输入。这个服务器的本质是一台状态机：每个连接的状态就是「它的缓冲里攒了多少字节」，程序按事件逐次推进各连接的状态，没有阻塞等待。

三种方案里，事件驱动避免了进程/线程的创建与切换开销，状态全部集中在一张表里，调试时一目了然；代价是代码被拆成回调和状态机，控制流不再是自顶向下的直线，而且单个执行流无法利用多核。现代高性能服务器（nginx、Redis 等）正是这条路，Linux 上用比 select 更高效的 epoll。

### Web 基础：HTTP

Web 内容以 MIME 类型（如 text/html、image/jpeg）标记的对象为单位；每个对象有一个唯一的名字 URL（统一资源定位符），形如 http://www.cmuhina.org:80/home.html，由协议、主机名、端口与路径组成。浏览器（客户端）与 Web 服务器之间按 HTTP 协议对话：一次 HTTP 事务 = 客户端发一个请求，服务器回一个响应。

请求的第一行是请求行：方法（GET 取内容、POST 提交表单）、URI、协议版本；随后是若干「首部名: 值」的头部行，最后以一个空行结束请求；POST 等方法在空行后还跟实体体。响应也由状态行（版本、状态码、短语）、头部行与空行后的内容组成：

```text
GET /index.html HTTP/1.1
Host: www.example.com
User-Agent: hina-notes/1.0

HTTP/1.1 200 OK
Content-type: text/html
Content-length: 1256
```

| 状态码 | 含义 |
| --- | --- |
| 200 | 成功，内容已附上 |
| 301 | 已搬走，Location 头给出新地址 |
| 404 | 找不到该资源 |
| 501 | 服务器不实现该方法 |

内容分两类：静态内容就是文件，服务器原样送出；动态内容由服务器现场执行一个程序生成——浏览器与服务器都看不见区别，双方只认 HTTP 报文。

### Tiny Web 服务器

Tiny 是教材用约四百行写成的示范 Web 服务器，麻雀虽小五脏俱全，是 Proxy Lab 之前必须读懂的参考。主循环仍是 echo 服务器的骨架（open_listenfd + accept），差别只在每条连接交给 doit() 处理：

```c
void doit(int fd) {
    char buf[MAXLINE], method[MAXLINE], uri[MAXLINE], version[MAXLINE];
    char filename[MAXLINE], cgiargs[MAXLINE];
    rio_t rio;
    struct stat sbuf;

    rio_readinitb(&rio, fd);
    rio_readlineb(&rio, buf, MAXLINE);          /* read request line */
    sscanf(buf, "%s %s %s", method, uri, version);
    read_requesthdrs(&rio);                     /* consume all headers */

    parse_uri(uri, filename, cgiargs);           /* static or dynamic? */

    if (stat(filename, &sbuf) < 0) {            /* no such file */
        clienterror(fd, filename, "404", "Not found", "no such file");
        return;
    }

    if (S_ISREG(sbuf.st_mode))                  /* static content */
        serve_static(fd, filename, sbuf.st_size);
    else                                        /* dynamic content */
        serve_dynamic(fd, filename, cgiargs);
}
```

三个环节值得注意。其一，read_requesthdrs() 逐行读头部直到空行——头部没读完就动手响应，客户端与服务器两头都会乱套，这是初学者最容易忽略的步骤。其二，parse_uri() 检查 URI 里是否含 cgi-bin：不含就把 URI 翻译成本地文件名（静态）；含则拆出程序名与参数串（动态）。其三，stat() 检查文件存在与类型：不存在回 404；是普通文件走静态，否则走动态。

serve_static() 用三个系统调用把文件送出去：open() 打开、mmap() 把整个文件映射进自己的地址空间（内核替你把文件读进内存页）、write() 一次性写往连接描述符，最后 munmap() 解除映射。MIME 类型按文件后缀从一张小表里查（html 对应 text/html，gif 对应 image/gif 等）：

```c
void serve_static(int fd, char *filename, int filesize) {
    int srcfd;
    char *srcp, buf[MAXLINE], filetype[MAXLINE];

    srcfd = open(filename, O_RDONLY, 0);       /* open the file */
    srcp = mmap(0, filesize, PROT_READ,        /* map it into memory */
                MAP_PRIVATE, srcfd, 0);
    close(srcfd);
    get_filetype(filename, filetype);           /* look up MIME type */
    sprintf(buf, "HTTP/1.1 200 OK\r\n"
                 "Content-type: %s\r\n\r\n", filetype);
    rio_writen(fd, buf, strlen(buf));           /* response header */
    rio_writen(fd, srcp, filesize);             /* response body */
    munmap(srcp, filesize);
}
```

serve_dynamic() 把生成内容的活儿外包给一个 CGI 程序（Common Gateway Interface，公共网关接口）：fork 一个子进程，把 CGI 参数装进环境变量 QUERY_STRING，用 dup2() 把子进程的标准输出重定向到连接描述符，再 execve 执行该程序；父进程 waitpid() 等它结束。CGI 程序因此可以完全不管网络——它只管往 stdout 打印，打印的内容就成了 HTTP 响应的正文：

```c
void serve_dynamic(int fd, char *filename, char *cgiargs) {
    char buf[MAXLINE], *emptylist[] = { NULL };
    pid_t pid;

    sprintf(buf, "HTTP/1.1 200 OK\r\n"
                 "Content-type: text/html\r\n\r\n");
    rio_writen(fd, buf, strlen(buf));           /* headers first */

    pid = fork();
    if (pid == 0) {                             /* child runs the CGI */
        setenv("QUERY_STRING", cgiargs, 1);
        dup2(fd, STDOUT_FILENO);                /* stdout -> connection */
        execve(filename, emptylist, environ);
    }
    waitpid(pid, NULL, 0);                      /* parent reaps the child */
}
```

### 代理与调试工具箱

代理（proxy）站在客户端与真实服务器中间：对客户端它是服务器，对真实服务器它是客户端。Proxy Lab 将实现一个向 Tiny 转发请求的代理，起步是串行版本，之后升级成并发版本；两个基本功是解析（把「端口号 + URI」拆成主机名、端口与路径）与转发（以客户端身份向真实服务器发请求、把响应原样回传）。这一讲只给概念，实现留给实验。

调试网络程序有一套顺手的工具。telnet 可以手写 HTTP：连上 80 端口，逐行敲请求行与头部，亲眼看服务器的响应，是验证「服务器到底听不听得懂协议」的最直接办法：

```bash
linux> telnet localhost 5000
Trying 127.0.0.1...
Connected to localhost.
GET /index.html HTTP/1.1
Host: localhost

HTTP/1.1 200 OK
Content-type: text/html
Content-length: 1256
```

netstat 列出本机全部套接字的状态（监听中、已连接、TIME_WAIT 等），服务器「到底绑上端口没有、连接堆积了多少」一眼便知。抓包工具 Wireshark 则能看每一个字节的来往，协议层面出了诡异问题（半包、粘包、乱序）时再上它。建议的排查顺序：telnet 验证协议行为，netstat 验证连接状态，Wireshark 最后看字节。

### 本讲小结

- 串行服务器会被一个慢客户端绑架；并发方案有三：每连接一个进程、每连接一个线程、单进程 select 事件驱动。
- fork 方案要在父子两侧各自关掉多余描述符；线程方案要用 malloc 包装传参并 detach。
- select 用 fd_set 位图同时盯住所有描述符，事件驱动服务器把每条连接的状态收进一张池表，本质是显式状态机。
- HTTP 事务 = 请求（请求行 + 头部 + 空行 [+ 实体]）与响应（状态行 + 头部 + 内容）；GET/POST、200/404、MIME 类型。
- Tiny 的链路：doit 分发，read_requesthdrs 读空头，parse_uri 判静动，stat 查文件；静态用 open + mmap + write，动态用 CGI：fork + 环境变量 + dup2 + execve。
- 代理两头各演一边；调试顺序：telnet 验协议、netstat 看连接、Wireshark 看字节。
