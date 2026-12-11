> 本页实验说明由海纳协会依据蒋炎岩老师 2026 春季学期 MiniLab M7 的官方实验讲义（jyywiki.cn，CC BY-NC 4.0）整理编纂成文；讲义为提纲，本页补全了讲解与做法，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## [M7] HTTP 服务器 httpd（本机实验）

### 1. 背景：HTTP 与 CGI

HTTP（Hypertext Transfer Protocol）是互联网上使用最广泛的应用层协议之一：从《操作系统》课程网站这样的静态网页，到教务系统、能在浏览器里直接使用的在线 Office，背后都是 HTTP 服务器。它的原理比想象中简单——一个文本协议：服务器从客户端接收一个文本请求，处理后返回一个响应。一个典型的请求长这样：

```text
GET /index.html HTTP/1.1
Host: www.example.com
User-Agent: Mozilla/5.0
```

请求行是「GET /index.html HTTP/1.1」：GET 是请求方法，表示获取资源（此外还有 POST、PUT、DELETE 等）；/index.html 是资源路径，就是浏览器地址栏里域名后面的部分；HTTP/1.1 是协议版本。请求头每行一个字段：Host 指定主机名（很多网站会直接拒绝用 IP 访问）；User-Agent 是客户端软件信息——网页能「识别」手机和电脑、有些网站拒绝 curl，都靠它。请求头以一个空行结束；方法要求携带数据时（例如 POST 上传表单），空行后跟消息体，字节长度由 Content-Length 精确指明。

服务器收到请求后，根据资源路径决定怎么响应：要么从本地文件系统读一个文件返回，要么调用另一个程序来生成内容——后者就是俗称的「后端」。HTTP 协议本身无状态，需要登录态的功能靠 Cookie、Session 或 Token 机制补齐。本实验要实现的后端机制是 CGI（Common Gateway Interface）：服务器收到 /cgi-bin/ 开头的请求时，解析出要执行的 CGI 程序——它可以是编译出的二进制，也可以是 Python、Shell 脚本；用 fork 创建子进程执行它，把请求方法、查询字符串等信息通过环境变量传进去；CGI 程序在自己的标准输出上打印一个完整的 HTTP 响应，服务器原样发回客户端。

以请求 GET /cgi-bin/hello?name=world 为例：服务器执行 cgi-bin/hello，设置 REQUEST_METHOD=GET、QUERY_STRING=name=world，CGI 程序输出的响应体例如是：

```text
Content-Type: text/plain

Hello, world!
```

注意 CGI 程序必须自己输出完整的 HTTP 响应；文件不存在、权限不足等错误情况要由服务器妥善处理。服务器返回的响应与请求结构对应：状态行（协议版本、三位状态码、原因短语）、响应头（Content-Type、Content-Length、Connection 等）、空行，然后是消息体——可以是 HTML、JSON、纯文本或二进制数据；Connection 为 close 时发送完毕即关闭连接，否则保持连接等待复用。框架里附带的 echo 脚本（bash 写成）会把请求方法、参数、环境变量和日期回显出来，是实现正确时的「验收样板」。

### 2. 官方要求

命令行界面是 httpd [port]，监听指定端口（默认 8080），支持多线程处理并发到达的 HTTP 请求。三条硬性要求：

- 处理 GET /cgi-bin/ 开头的 URL：调用 CGI 程序返回动态内容；路径非法或 CGI 脚本不存在时返回 404；CGI 程序执行失败时返回 500。CGI 自己输出的状态码（例如 403）也要如实转发给客户端并记入日志；
- 并发到达的请求应当尽快接收、尽可能并行处理，但并行执行的请求数不得超过 4——评测时 CGI 脚本可能执行很长时间，超出 4 个的请求必须在别处排队，而不是把执行槽全部占死；
- 按请求到达的顺序输出日志到标准输出，每次输出后立即 fflush。日志请调用框架提供的 log_request 函数，格式是：

```c
printf("[%s] [%s] [%s] [%d]\n", timestamp, method, path, status_code);
```

正确性标准分两档。Easy：能正确解析 URL、传递环境变量 REQUEST_METHOD 与 QUERY_STRING、返回 CGI 输出。Hard：并发压测时各 CGI 脚本的处理时间差异显著，日志仍要按请求到达的顺序出现，且状态码正确——注意到达顺序不等于完成顺序，先到的请求可能后完成，日志必须缓冲到轮到它时再打印。涉及的响应状态码：

| 状态码 | 何时出现 |
| --- | --- |
| 200 | CGI 正常执行并输出了完整响应 |
| 404 | 路径非法，或 CGI 脚本不存在 |
| 500 | CGI 程序执行失败 |
| 403 等其他 | CGI 程序自己输出的状态码，服务器如实转发 |

### 3. 为什么站内不能在线评测

这个实验的程序要监听一个 TCP 端口、等待外部连接进来。站内判题是封闭容器：评测程序只能在容器里启动你的程序、观察它的标准输出与退出状态，既不能从外部访问它监听的端口，也不便模拟成百上千条并发 TCP 连接。所以 M7 在站内不提供在线判题，和 M6 一样属于本机实验：请在本机完成开发与测试，对照本页的标准自查；正式评测以课程官方 Online Judge 为准（git pull origin M7 拉框架，make submit 提交，token 发放到学号邮箱）。

### 4. 本地完整做法

第一步：拉代码、起服务。

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git   # clone the lab repo (once)
git pull origin M7                                 # fetch the M7 framework
# build inside the lab directory, then start the server:
./httpd 8080                                       # listen on port 8080
curl -i http://localhost:8080/cgi-bin/echo         # smoke-test the CGI path
```

启动后先在浏览器里访问 http://localhost:8080/ 下的任意路径：未改造的框架会返回 Under construction——你的浏览器能直接访问你自己的 Web 服务，这是迈向互联网时代的第一步。再访问 /cgi-bin/echo：能看到请求方法、参数、环境变量和日期，说明 CGI 通路已经打通。

第二步：读懂框架。核心是 handle_request，它把连接描述符当成可以读写的对象，recv 收请求、拼一个 HTTP/1.1 200 响应、send 发回、close 关闭：

```c
void handle_request(int client_socket) {
    char buffer[BUFFER_SIZE];
    int bytes_received = recv(client_socket, buffer, BUFFER_SIZE - 1, 0);
    if (bytes_received <= 0) {
        return;
    }
    buffer[bytes_received] = '\0';
    const char *response_body = "Under construction";
    int body_length = strlen(response_body);
    char content_length_header[64];
    sprintf(content_length_header, "Content-Length: %d\r\n", body_length);
    send(client_socket, "HTTP/1.1 200 OK\r\n", 17, 0);
    send(client_socket, "Content-Type: text/plain\r\n", 26, 0);
    send(client_socket, content_length_header, strlen(content_length_header), 0);
    send(client_socket, "Connection: close\r\n", 19, 0);
    send(client_socket, "\r\n", 2, 0);
    send(client_socket, response_body, body_length, 0);
    close(client_socket);
}
```

send 与 recv 就是 socket 版的 read 和 write；main 函数完成 socket、bind、listen、accept 的初始化循环。改造方向依次是：解析请求行与请求头；URL 以 /cgi-bin/ 开头时 fork 子进程、设置环境变量、execve 执行 CGI 程序，并用管道把子进程的标准输出接回连接；用线程池或信号量把并行度限制在 4 以内，同时让排队的请求先完成接收；日志按到达顺序缓冲输出，每条之后 fflush。收工前对照自查：

- 并发测试：开多个终端同时 curl，让不同 CGI 的执行时间长短悬殊，检查日志顺序是否等于到达顺序、状态码是否正确；
- 错误路径：请求不存在的脚本应得 404；让 CGI 以非零退出码失败应得 500；CGI 输出 403 时客户端应原样收到 403；
- 界限测试：第 5 个并发请求不能被丢掉，也不能把并行度顶到 4 以上。

### 5. AIGC 口径

实验讲义的原话值得照录：这个实验对大语言模型来说是「刚好适合」的任务——连参考实现都是 LLM 一次生成正确的。但为了学习效果，请你不要让 AI 直接生成实现。可以借助 AI 查阅 CGI 的相关标准、解释任何不理解的概念、复盘你的设计思路；socket、fork/execve、环境变量、线程同步这些操作系统接口是闭卷期末的主要考点，亲手调用、亲手调试的价值远大于「把它跑通」。
