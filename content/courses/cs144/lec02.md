# 第 2 讲：应用层与套接字编程（Application Layer and Socket Programming）

> 本页讲义由海纳协会依据 Stanford CS144 官方课程材料（课程讲义、实验文档与讲座录像）整理编写，中英文逐段对照；如有出入以官方材料为准。官方材料版权归 Stanford CS144 课程组，整理与中文译文 © 海纳协会。本页是非官方讲义，仅供本校师生内部非商业学习交流使用，不得对外转载。

上一讲俯瞰了互联网的骨架：节点、链路、分组与尽力而为。本讲沿分层继续向上，抵达最顶端——应用层：进程如何跨网络找到彼此、操作系统交给程序员的接口长什么样，以及用它亲手写出第一个网络程序（CS144 的 webget 实验）。最后用它引出整门课的主角：可靠字节流抽象。

## 2.1 应用层协议要什么

应用层住着形形色色的应用：浏览器与 Web 服务器、邮件客户端与邮件服务器、解析域名的 DNS。每一种网络通信都由一个**应用层协议**（application-layer protocol）规定，它回答四个问题：交换哪些**报文类型**（如请求与响应）；每条报文的**语法**（有哪些字段、什么格式）；各字段的**语义**（什么含义、如何回应）；以及进程**何时、如何**发送报文。

协议选型之前，先要回答更基础的问题：应用对下层传输服务有什么需求？不同应用的需求悬殊：

- **可靠交付**：文件、邮件、银行转账必须一字不差；视频通话丢一两帧反倒无伤大雅；
- **吞吐量**：视频流要有最低带宽保障；短信、域名查询则用多少算多少；
- **时延**：通话与游戏在乎毫秒；邮件晚几秒无人察觉；
- **安全性**：密码与卡号要防窃听、防篡改。

没有哪种传输服务能同时讨好所有应用，于是互联网提供两个极端：**TCP** 提供面向连接的可靠字节流（外加拥塞控制，第 4 讲）；**UDP** 只提供最小化的尽力而为数据报。本课的主角是 TCP——webget、邮件、大文件下载全靠它。

## 2.2 客户端-服务器模型

应用之间的通信，说到底是分处两台主机的两个**进程**之间的通信。最普遍的组织方式是**客户端-服务器模型**（client-server model）：**服务器**（server）常年开机、守着固定地址、同时服务许多客户；**客户端**（client）主动发起通信、用完即走。浏览器与 Web 服务器、邮件客户端与邮件服务器，都是这个样子。同一条 TCP 连接的两端地位并不对等——一端监听、一端发起，这个不对称正是下一节套接字 API 的主角。也有另一类架构让每台机器既当客户又当服务器（对等网络 P2P，如 BitTorrent），本课不展开。

## 2.3 进程寻址：IP 地址与端口

要把报文送到对方主机上的特定进程，需要两级地址。**IP 地址**（IP address）标明对方**主机**在互联网上的位置，如 171.64.65.14（IPv4 写法：点分四组、每组 8 位）。**端口号**（port number）在同一台主机内部标明**由哪个进程（套接字）接收**：16 位整数，取值 0–65,535。官方实验文档的脚注里有一对现成的例子：主机名 cs144.keithw.org 的数字等价物是 171.64.65.14，服务名 http 的数字等价物是 80（一个 TCP 端口号）。

一些著名服务常年占用**周知端口**（well-known port，0–1023）：http 用 80，https 用 443，smtp 用 25，DNS 用 53，ftp 用 21。操作系统靠端口号做**多路分用**（demultiplexing）：一块网卡只有一个 IP，机器上却同时跑着浏览器、聊天软件、游戏几十条连接；到达的 TCP 报文段按首部里的**四元组**（源 IP、源端口、目的 IP、目的端口）查表，找到对应的套接字、交给对应的进程——官方考题里「一边看网课一边逛博客，报文段为什么不会串台」考的正是这一点。

## 2.4 TCP 流式套接字 API

两台主机上互不知晓的进程，各自把报文交给自己的操作系统，再由网络转交。两边各自的「门」，就是**套接字**（socket）：应用程序只看得见套接字，发送进程把报文推出门，接收进程从门里取。使用 TCP 时，套接字向程序员呈现的是**流式套接字**（stream socket）的样子：一个普普通通的文件描述符，像磁盘文件、像 stdin/stdout。官方实验对它的描述值得原样记住：两个流式套接字一旦接通，写进一端的字节序列，最终会按同样的顺序、从另一端逐个出来。

Linux 内核把 TCP 的全部复杂度——三次握手、确认重传、流量控制——都藏在这五个系统调用背后：

```c
int fd = socket(AF_INET, SOCK_STREAM, 0);     // socket(): ask the OS for a stream socket
connect(fd, &server_addr, sizeof server_addr); // connect(): reach out to (IP, port)
write(fd, buf, len);                          // write(): push bytes into the stream
n = read(fd, buf, sizeof buf);                // read(): pull bytes out (blocks until data or EOF)
close(fd);                                    // close(): end the connection
```

五个调用逐一拆解：

- `socket()`：向内核要一个套接字。此刻它还没有地址、没有连接，只是一个待接线的端点；
- `connect()`：主动向（IP 地址，端口）发起连接。内核替你完成 TCP 三次握手——报文往返网络的那段时间，本进程只是在等待返回；
- `write()`：把字节拷进内核发送缓冲区就算返回。它只保证「内核收下了」，不保证「对方收到了」——字节真正出网是内核异步完成的；
- `read()`：从接收缓冲区取字节；缓冲区空了就阻塞等待。返回 0 字节是特殊信号——**EOF**（end of file）：对端已关流且数据取尽；
- `close()`：关闭本端。内核把剩余数据发完，再发 FIN 告别，对端的 `read()` 随后会看到 EOF。

值得现在就烙下的认知：`write()` 返回不等于数据离开网卡，`read()` 返回不等于数据刚到——套接字两侧隔着一整台 TCP 协议机器。第 3、4 讲会拆开这台机器，此处只需信任它。

## 2.5 UDP 简述

UDP 给应用的是另一个极端：**数据报套接字**（datagram socket）。不建立连接、不握手；每次 `sendto()` 把一个完整数据报连同（目的 IP，端口）交给内核，一次性尽力送达；接收端 `recvfrom()` 取出完整数据报与来源地址。没有顺序、没有重传、没有流量控制——换来的是极小的开销与最短的往返。DNS 的一次查询、实时音视频、多人游戏，是它的主场。

UDP 之上并非注定不可靠——可靠完全可以自己搭。官方考题里两位工程师的争论是绝佳一例：工程师 A 提议「TCP over UDP」——程序自己生成 TCP 报文段、连同 TCP 首部一起塞进 UDP 套接字，由操作系统套上 UDP 首部再发出去；工程师 B 反对：「TCP 与 UDP 相反，要可靠就必须用内核的 TCP 套接字。」官方答案是 A 对：TCP 之所以可靠，靠的是端到端的确认与重传，而这些机制完全可以架在任何尽力而为的承运人之上——包括 UDP。现实中的 QUIC 协议正是这么做的（在 UDP 上自建可靠传输），而 CS144 的后半程，正是让你亲手在不可靠的数据报之上搭建自己的 TCP。

## 2.6 URL 解析

webget 程序收到的输入是一个 URL。以官方实验用的例子为例：

```
http://cs144.keithw.org/hello
```

三段结构一眼可辨：**方案**（scheme）`http` 指明用什么协议（隐含默认端口 80）；**主机**（host）部分从 `//` 之后到第三个斜杠，是 `cs144.keithw.org`；**路径**（path）从第三个斜杠起，是 `/hello`。官方实验的手工环节正是让你把这两部分分别敲出来——它们将分别进入 HTTP 请求的不同字段。主机后面还可以跟 `:port`（端口号）覆盖默认端口，本讲的例子都用默认的 80。

## 2.7 用 telnet 手写 HTTP 请求

HTTP 是文本协议：报文就是一行行可读字符。官方实验让你冒充浏览器，手动取一个网页。`telnet cs144.keithw.org http` 打开到 80 端口的 TCP 连接，之后逐行敲入（回车由 telnet 负责变成回车加换行）：

```
GET /hello HTTP/1.1
Host: cs144.keithw.org
Connection: close

```

三行的含义：请求行 `GET /hello HTTP/1.1` 写明方法 GET、路径与协议版本；`Host` 首部告知主机名——一台服务器可用一个 IP 服务多个网站，靠它分辨；`Connection: close` 声明本次请求之后即断开，服务器发完响应就关闭自己的发送方向，客户端随即看到 EOF。最后的**空行**是请求的组成部分——它告诉服务器「首部到此为止」。注意 HTTP 规定每行必须以回车加换行（`\r\n`）结束；在 telnet 里敲普通回车恰好等价，但写程序时必须显式写出。

服务器随后送回的，正是浏览器收到的同一份响应，只是浏览器平时替你解析掉了开头的一串首部。把这场对话交给一个 C++ 程序自动完成，就是接下来两个小节的事。

## 2.8 HTTP 请求与响应的报文格式

HTTP 报文是严格的行文格式：**请求**由请求行、若干首部行、一个空行与可选正文构成；**响应**由状态行、首部行、空行与正文构成。把 §2.7 的整场对话（下行是请求，上行是响应，正文以示意内容代替）抄录如下：

```
GET /hello HTTP/1.1
Host: cs144.keithw.org
Connection: close

HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 13

Hello, world!
```

状态行里的 `200` 是**状态码**（status code）：首位 2 表示成功、4 表示客户端出错（如 `404 Not Found`）、5 表示服务器出错。更细的分类、缓存、持久连接以及 HTTP/2、HTTP/3 的演进留到第 7 讲；此处只需要看得懂 `200`。`Content-Length` 告知正文的字节数，本可用来判断响应何时结束；但 webget 里不必解析它——因为 `Connection: close` 已承诺服务器发完就关，**读到 EOF 即响应结束**。

## 2.9 webget：第一个网络程序

Checkpoint 0 的正式任务：在 `apps/webget.cc` 里实现 `get_URL(host, path)`——不借助浏览器，用操作系统的流式套接字完成一次取页。骨架一共五步：

```
void get_URL(host, path):
    1. create a TCPSocket
    2. connect() it to Address(host, "http")   -- "http" means TCP port 80
    3. write() the three request lines, each ending with \r\n, then the empty \r\n line
    4. repeatedly read() and print, until the socket reaches EOF
    5. close() the socket
```

官方文档的三条提示，句句是前人血泪：HTTP 每行必须以 `\r\n` 结尾，只写 `\n` 或 `std::endl` 都不行；`Connection: close` 不可省略——它换来 EOF 这个「响应结束」的信号；**一次 `read()` 不够**——响应可能分多次到达，必须循环读到 EOF。整个函数官方预计约八行。判题时服务器会换用别的主机名与路径，所以不要把 cs144.keithw.org 写死在程序里。

## 2.10 字节流抽象：为 lab 0 的 ByteStream 铺路

回头看 §2.4 的流式套接字：`write()` 任意多次、`read()` 按序取出、`close()` 之后对端见 EOF——这套「写端进、读端出、保序、有终点」的接口，就是**可靠字节流**（reliable byte stream）抽象。互联网本身并不提供它：网络只给尽力而为的数据报；站在两端把它造出来的，是主机操作系统里的 TCP。

lab 0 的收官任务，是把这套接口在**内存里**亲手实现一遍。官方给出的 ByteStream 接口分写端与读端两侧：

```cpp
// interface for the writer
void push( std::string data );        // push data, but only as capacity allows
void close();                         // signal that the stream has reached its ending
uint64_t available_capacity() const;  // how many bytes may be pushed right now
uint64_t bytes_pushed() const;        // total bytes pushed so far

// interface for the reader
std::string_view peek() const;        // peek at the next bytes in the buffer
void pop( uint64_t len );             // remove len bytes from the front
uint64_t bytes_buffered() const;      // bytes currently buffered (pushed, not popped)
uint64_t bytes_popped() const;        // total bytes popped so far
```

官方实验特别强调了**容量**（capacity）的语义：容量限制的是**任意时刻驻留在内存里**（已写未读）的字节数，**不是**流的长度。容量仅 1 字节的 ByteStream 也能承运数 TB 的流——只要写端每次推 1 字节、读端取走后写端才能再推。这正是**流量控制**（flow control）的雏形：读端消费，写端才被允许前进。流是有限的：写端 `close()` 之后不再有字节进来，读端读尽缓冲便到达流的结尾。单线程即可，无需加锁；官方基准要求吞吐不低于 0.1 Gbit/s。

把这块积木握在手里，这门课的主线就齐了：webget 站在**用** TCP 的一侧（内核替你实现了字节流），lab 0 把它在内存里复刻一遍，之后的 checkpoint 则要把「不可靠数据报进、可靠字节流出」从内核手里接过来，自己实现 TCP。下一讲先补齐地基：尽力而为之上，可靠传输的原理。
