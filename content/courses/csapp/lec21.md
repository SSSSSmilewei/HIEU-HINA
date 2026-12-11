> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 21 讲：网络编程 I

到目前为止，本课程讨论的都是「一台机器上发生的事」。从这一讲起，视野扩大到多台主机：网络编程（network programming）研究运行在不同机器上的进程如何通信。本讲先看网络的结构（以太网、Internet、协议栈），再抽象出程序员关心的模型（客户端与服务器、套接字、TCP 字节流），最后拼成一对完整可运行的 TCP echo 程序。

学完本讲应当能回答：数据从一台主机到另一台要经过哪些层次与设备？端口号为什么必须用 htons() 转成网络字节序？accept() 到底做什么、三次握手发生在哪里？

### 网络是什么：从以太网到 Internet

计算机网络是由通信链路和分组交换设备连接起来的一组主机，经典描述是「自治系统的互联」：每台主机都是独立计算机，跑自己的协议栈；网络只负责把数据从一端搬到另一端。学网络编程，先分清「搬运的规则」与「搬运工看不见的细节」。

#### 以太网：局域网的最低层

最底层是局域网（LAN）技术，今天最常用的是以太网（Ethernet）：一台交换机（switch）连接若干主机，传输单位是帧（frame），帧由头部（含目的与源 MAC 地址）和载荷组成。每个以太网接口出厂带全球唯一的 48 位 MAC 地址；交换机学习「哪个 MAC 出现在哪个端口」，据此把帧转发到正确端口。

以太网只解决「一个段内」的通信。它不知道数据最终要去另一栋楼的另一台机器——把「段」扩展成「世界」的，是往上的 IP 层。

#### Internet：用 IP 把网络连起来

Internet 来自 internetwork（网络的网络）：用统一的地址与转发规则把无数彼此独立的以太网段缝合起来。每台主机拥有一个 IP 地址（IPv4 为 32 位，点分十进制写法如 128.2.234.216）；连接多个网络、专职转发的设备叫路由器（router），它按目的 IP 前缀查路由表，把分组（packet）逐跳搬往目的主机。

IP 提供的是无连接（connectionless）、尽力而为（best-effort）的服务：每个分组独立选路，网络不保证按序到达、不保证不丢失不重复。这种「不可靠」是刻意的设计：网络核心保持极简，把差错恢复推到边缘主机——这正是 TCP 存在的原因。

| 层次 | 覆盖范围 | 地址 | 转发设备 |
| --- | --- | --- | --- |
| 以太网（链路层） | 一个局域网段 | 48 位 MAC | 交换机 |
| Internet（网络层） | 全球 | 32 位 IP | 路由器 |

发送数据时：应用写数据，传输层切分并加端口信息，IP 层套上 IP 头，链路层封装成帧交给交换机；对端按相反顺序逐层剥头。这种「每层只认识下一层」的结构就是协议栈（protocol stack）。

### 协议栈：分层与封装

协议栈把网络功能划成若干层：每层向上提供明确定义的服务，向下使用下一层的服务；对等层之间的约定叫协议（protocol）。程序员日常打交道的主要是应用层与传输层，但要知道脚下还有两层在默默搬运：

| 层 | 职责 | 代表协议 |
| --- | --- | --- |
| 应用层 | 应用语义：请求、文档、会话 | HTTP、SSH、DNS |
| 传输层 | 进程到进程的端到端传输 | TCP、UDP |
| 网络层 | 主机到主机的分组转发 | IP |
| 链路层 | 相邻节点间的帧传输 | 以太网 |

换掉一层的实现（如把 Wi-Fi 换成有线）不影响其他层，这正是分层的好处。封装（encapsulation）是分层的物理形式：发送时每层把上层交付的数据当作载荷、加上自己的头部，接收时逐层剥掉再上交。内核实现传输层及以下，应用只看到「读写一个字节流」。

### 客户端-服务器模型

网络应用最普遍的组织方式是客户端-服务器模型（client-server model）：客户端（client）主动发起请求，服务器（server）被动等待、处理请求并返回响应。一台服务器一生服务大量客户端，每个客户端只与服务器短暂交互；这种一对多关系是 Web、数据库、邮件、游戏后端共同的基本形态。

两端角色不同：客户端跑在用户的桌面或手机上，何时发起请求由用户决定；服务器常驻机房，资源更强，开机即监听端口。发起与等待的差别直接体现在套接字 API 的用法上：客户端调 connect()，服务器调 bind()、listen()、accept()。

客户端要找到服务器需要两个坐标：标识「哪台机器」的主机名（如 www.cs.cmu.edu，由 DNS 翻译成 IP 地址），和标识「机器上哪个服务」的端口（如 80）。

### 套接字与端口

套接字（socket）是连接的端点（endpoint），由 IP 地址加 16 位端口号组成，写作 IP:port。一条 TCP 连接由两端的套接字共同唯一确定，称为套接字对（socket pair）：(客户端 IP : 客户端端口， 服务器 IP : 服务器端口)。

端口号标识主机上的一个服务进程：内核收到 TCP 报文段后，按目的端口找到对应套接字，把数据递给监听它的进程。0 到 1023 是熟知端口（well-known ports），分给标准服务：

| 端口 | 服务 | 用途 |
| --- | --- | --- |
| 22 | SSH | 加密远程登录 |
| 25 | SMTP | 邮件投递 |
| 80 | HTTP | 万维网 |
| 443 | HTTPS | 加密的万维网 |

客户端的端口不用程序员指定：内核在 connect() 时自动从临时端口区间（通常 1024 以上）挑一个空闲端口。服务器端口是「公开的地址」，客户端端口是「一次性的座位号」。

### TCP 与 UDP

传输层给应用两种服务。UDP（用户数据报协议，User Datagram Protocol）是无连接的数据报服务：sendto() 发一个数据报，recvfrom() 收一个，彼此独立；不保证到达、不保证顺序，像寄平信——便宜直接，丢了自认倒霉。

TCP（传输控制协议，Transmission Control Protocol）是面向连接的可靠字节流（reliable byte stream）：connect() 建立连接后，双方各得到一条全双工字节管道，一端 write() 写入的字节保证按序、不丢、不重复地出现在另一端 read() 里。确认重传、序号、流量控制、拥塞控制全藏在内核里，程序员只看到「可靠的字节流」这一个抽象。

| 维度 | TCP | UDP |
| --- | --- | --- |
| 连接 | 三次握手建立连接 | 无连接，直接发送 |
| 交付 | 可靠、按序、无消息边界 | 尽力而为、数据报有边界 |
| 适用 | 网页、邮件、文件传输 | 流媒体、游戏、DNS 查询 |

TCP 的连接建立叫三次握手（three-way handshake）：客户端发 SYN，服务器回 SYN-ACK，客户端再回 ACK。握手完全由两端内核完成，应用程序从未参与。客户端调 connect() 时内核代发 SYN 并阻塞到握手完成；服务器调 listen() 后，内核替它与每个前来握手的客户端完成握手，把已建立的连接排队。因此 accept() 的准确语义是「从队列取出一条已建立的连接」，它不参与握手。

accept() 返回一个全新的连接描述符（connected descriptor），与监听描述符（listening descriptor）不同：监听描述符终生只干一件事（接收连接请求），每条已接受的连接各有自己的连接描述符——同时服务多条连接的基础，具体做法留到下一讲。

### 套接字接口与地址结构

套接字接口（socket interface）是一族系统调用，随 BSD Unix 发布，如今是事实标准。思路与 Unix 文件 I/O 一致：先拿描述符，再对描述符读写。

| 系统调用 | 谁调用 | 作用 |
| --- | --- | --- |
| socket() | 客户端与服务器 | 创建套接字，返回描述符 |
| connect() | 客户端 | 主动发起连接，触发握手 |
| bind() | 服务器 | 把套接字与地址（IP:port）绑定 |
| listen() | 服务器 | 把套接字置为监听状态 |
| accept() | 服务器 | 取出已建立的连接，返回新描述符 |

socket() 的三个参数——协议族 AF_INET、类型 SOCK_STREAM、协议 0——表达「给我一个 IPv4 的 TCP 套接字」。客户端拿描述符后接着调 connect()；服务器依次调 bind()、listen()、accept()，这就是服务器三部曲。

#### sockaddr：一个「泛型」的地址结构

套接字接口用通用结构 sockaddr（两个字段：协议族 sa_family + 14 字节地址数据）充当所有地址类型的「公共父类型」，各协议族定义自己的具体结构（IPv4 用 sockaddr_in），传参时统一强转成 (SA *)（SA 是教材对 struct sockaddr 的简写）。IPv4 地址结构定义如下：

```c
struct sockaddr_in {
    short          sin_family;   /* AF_INET */
    unsigned short sin_port;     /* port, network byte order */
    struct in_addr sin_addr;     /* IP address, network byte order */
    unsigned char  sin_zero[8];  /* unused padding */
};
```

注意代码注释：sin_port 与 sin_addr 都要求网络字节序（network byte order）。网络字节序规定为大端（高位字节在低地址），而 x86-64 是小端机器——同样两个字节，两种解释读出的数完全不同。这两个字段被内核原样放进报文头部，头部格式是全球约定，所以填字段前必须用 htons()/htonl() 转换。忘记转换是最经典的 bug：想监听端口 5000（0x1388），把整数 5000 按小端塞进 sin_port，网络上按大端读出 0x8813 即 34835，客户端永远连不上 5000。IP 地址在 C 里是 32 位整数（in_addr），与点分十进制字符串的互转用 inet_pton()/inet_ntop()，日常编程很少直接用——下面的 getaddrinfo() 已把转换包含在内。

#### DNS 与 getaddrinfo()

人们记住的是主机名（hostname）如 www.cs.cmu.edu，把它翻译成 IP 地址的服务是域名系统（DNS）。老接口 gethostbyname() 已过时：结果放静态缓冲区（不可重入、非线程安全），且只支持 IPv4。现代接口 getaddrinfo() 线程安全（结果动态分配）、支持 IPv4 与 IPv6，把「主机名 + 服务名或端口」翻译成一条 addrinfo 链表，每条记录内嵌已填好的 sockaddr、地址族与套接字类型，拿来即可喂给 socket() 与 connect()。

getaddrinfo() 返回链表，因为一个主机名可能对应多个地址（多网卡、IPv4 与 IPv6 并存），应遍历逐个尝试直到某个地址连上；用完必须 freeaddrinfo() 释放。第二个参数可以是服务名或数字串；hints 结构还能限定地址族与套接字类型。

### 完整示例：TCP echo 客户端与服务器

零件齐了，开始搭整机。教材把「创建客户端套接字并连接」封装成 open_clientfd()，把「创建服务器监听套接字」封装成 open_listenfd()，getaddrinfo 的细节全部藏进去，对 IPv4 与 IPv6 通吃。

```c
int open_clientfd(const char *hostname, const char *port) {
    int clientfd;
    struct addrinfo hints, *listp, *p;

    memset(&hints, 0, sizeof(struct addrinfo));
    hints.ai_socktype = SOCK_STREAM;  /* TCP connection */
    hints.ai_flags = AI_NUMERICSERV;  /* port is a number */
    hints.ai_flags |= AI_ADDRCONFIG;  /* recommended */
    getaddrinfo(hostname, port, &hints, &listp);

    for (p = listp; p; p = p->ai_next) {
        if ((clientfd = socket(p->ai_family, p->ai_socktype,
                               p->ai_protocol)) < 0)
            continue;                  /* failed, try next */
        if (connect(clientfd, p->ai_addr, p->ai_addrlen) != -1)
            break;                     /* success */
        close(clientfd);               /* connect failed, try next */
    }

    freeaddrinfo(listp);
    if (!p)                            /* no address worked */
        return -1;
    return clientfd;
}
```

open_clientfd() 接收主机名与端口字符串，返回「已经连上服务器」的描述符，失败返回 -1。逐块读：hints 声明要 TCP、端口按数字解释、只要本机可用的地址族；getaddrinfo() 查出候选链表后，对每个候选先 socket() 拿描述符再 connect() 尝试，连上即跳出；connect() 失败必须 close() 再试下一个——描述符是资源，泄漏多了进程会打不开新文件。所有候选都失败才返回 -1。这就是容忍「一名多址」的健壮客户端模板。

有了它，echo 客户端的主程序很短：解析命令行的主机名与端口，调 open_clientfd() 拿到描述符并用 rio_readinitb() 包成带缓冲的 robust I/O 流；主循环里 fgets() 从键盘读一行，rio_writen() 整行发出，rio_readlineb() 读回服务器回送的一行并打印，直到 fgets() 遇到文件尾退出循环，close() 收尾。骨架与第 16 讲的文件 I/O 一模一样：open_clientfd() 充当「打开」，close() 充当「关闭」。注意「一次写一行、一次读回一行」靠的是服务器逐行回送、行以换行结尾的约定——TCP 只保证字节按序到达，「行」不是字节流的天然单位。

```c
int open_listenfd(const char *port) {
    struct addrinfo hints, *listp, *p;
    int listenfd, optval = 1;

    memset(&hints, 0, sizeof(struct addrinfo));
    hints.ai_socktype = SOCK_STREAM;
    hints.ai_flags = AI_PASSIVE | AI_ADDRCONFIG;  /* server side */
    hints.ai_flags |= AI_NUMERICSERV;
    getaddrinfo(NULL, port, &hints, &listp);

    for (p = listp; p; p = p->ai_next) {
        if ((listenfd = socket(p->ai_family, p->ai_socktype,
                               p->ai_protocol)) < 0)
            continue;

        /* eliminate "Address already in use" error from bind */
        setsockopt(listenfd, SOL_SOCKET, SO_REUSEADDR,
                   (const void *)&optval, sizeof(int));

        if (bind(listenfd, p->ai_addr, p->ai_addrlen) == 0)
            break;
        close(listenfd);
    }

    freeaddrinfo(listp);
    if (!p)
        return -1;

    if (listen(listenfd, LISTENQ) < 0) {
        close(listenfd);
        return -1;
    }
    return listenfd;
}
```

open_listenfd() 只接收端口号，返回「已绑定并进入监听状态」的描述符。三个细节：其一，AI_PASSIVE 表示这是服务器，主机名传 NULL，返回「本机任意地址」的通配地址，bind() 因此能接受发往任何网络接口的连接。其二，SO_REUSEADDR 治经典报错「Address already in use」——服务器主动关连接后端口会短暂停留在 TIME_WAIT，不设此选项重启时 bind() 会失败。其三，bind() 之后还差 listen()：它把「主动」套接字转成被动监听套接字并声明队列长度，两步做完服务器才开门营业。

服务器主程序则是握着监听描述符进入不返回的主循环：

```c
int main(int argc, char **argv) {
    int listenfd, connfd;
    socklen_t clientlen;
    struct sockaddr_storage clientaddr;
    char client_hostname[MAXLINE], client_port[MAXLINE];

    if (argc != 2) {
        fprintf(stderr, "usage: %s <port>\n", argv[0]);
        exit(0);
    }

    listenfd = open_listenfd(argv[1]);
    while (1) {
        clientlen = sizeof(struct sockaddr_storage);
        connfd = accept(listenfd, (SA *)&clientaddr, &clientlen);
        getnameinfo((SA *)&clientaddr, clientlen,
                    client_hostname, MAXLINE,
                    client_port, MAXLINE, 0);
        printf("Connected to (%s, %s)\n", client_hostname, client_port);
        echo(connfd);
        close(connfd);
    }
    exit(0);
}
```

accept() 用 sockaddr_storage 接收客户端地址——这个结构大到装得下任何协议族的地址；返回的 connfd 是这条连接专属的连接描述符。getnameinfo() 是 getaddrinfo() 的镜像，把地址翻译回「主机名 + 端口」打日志。回显逻辑在 echo() 里：循环 rio_readlineb() 读一行、rio_writen() 写回一行直到 EOF；close(connfd) 释放资源，回到循环顶再取下一条连接。

两个程序都依赖 csapp.c（封装函数与 Rio 包），一起编译即可。跑通后做个实验：让一个客户端连上并停在输入处，再用第二个客户端连同一端口。connect() 会立刻成功——握手由内核完成并已排队——但服务器迟迟不理第二个客户端：它正阻塞在第一个连接的 echo() 里。这就是串行服务器的根本局限，正是下一讲要解决的问题。

### 本讲小结

- 以太网与交换机负责段内转发，IP 与路由器负责跨网逐跳；交付无连接、尽力而为，可靠与有序由 TCP 在端到端补齐。
- 协议栈分层、封装；内核实现传输层及以下，应用只看见字节流。
- 一条 TCP 连接由套接字对唯一确定；端口标识服务，熟知端口 22/25/80/443 由权威登记。
- 三次握手由内核完成；accept() 只是从队列取出已建立的连接并返回连接描述符。
- sockaddr_in 的 sin_port、sin_addr 必须网络字节序：填之前 htons()/htonl()，忘转会监听到完全不同的端口。
- getaddrinfo() 取代 gethostbyname()：线程安全、支持 IPv6、返回可遍历的链表；用完 freeaddrinfo()。
- open_clientfd()/open_listenfd() 是 TCP 客户端与服务器的地基；串行服务器一次只服务一个客户端。
