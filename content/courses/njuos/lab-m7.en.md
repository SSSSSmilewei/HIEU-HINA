> This lab guide was compiled into prose by the HIANA Association from the official lab handout of MiniLab M7 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0); the handout is an outline and this page fills in the explanations and the how-to — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M7] HTTP Server httpd (Local Lab)

### 1. Background: HTTP and CGI

HTTP (Hypertext Transfer Protocol) is one of the most widely used application-layer protocols on the Internet: everything from static pages such as the Operating Systems course website, to the university's educational-administration system and full office suites running inside the browser, is backed by an HTTP server. The principle is simpler than you think — it is a text protocol: the server accepts a text request from the client, processes it, and returns a response. A typical request looks like this:

```text
GET /index.html HTTP/1.1
Host: www.example.com
User-Agent: Mozilla/5.0
```

The request line is "GET /index.html HTTP/1.1": GET is the method, meaning "fetch this resource" (POST, PUT, DELETE and friends exist for other operations); /index.html is the resource path — the part after the domain in the address bar; HTTP/1.1 is the protocol version. Headers follow, one field per line: Host names the host (many sites reject bare-IP access outright); User-Agent identifies the client software — it is how pages "recognize" phones versus laptops, and why some sites refuse your curl. The headers end with an empty line; if the method carries a body (a POST upload, say), the body follows, its exact byte length given by Content-Length.

Upon receiving a request, the server decides by path: either read a file from the local file system and return it, or invoke another program to generate the content — the latter being what people call the "backend." HTTP itself is stateless; features that need login state rely on cookies, sessions, or tokens. The backend mechanism to implement in this lab is CGI (Common Gateway Interface): when a request URL starts with /cgi-bin/, the server resolves the CGI program to execute — it can be a compiled binary or a Python or Shell script; forks a child process to run it; passes the request method, the query string, and friends through environment variables; the CGI program prints a complete HTTP response on its standard output, and the server sends it back to the client verbatim.

Take GET /cgi-bin/hello?name=world as an example: the server executes cgi-bin/hello with REQUEST_METHOD=GET and QUERY_STRING=name=world set, and the CGI program might print:

```text
Content-Type: text/plain

Hello, world!
```

Note that the CGI program must itself output the complete HTTP response; error conditions such as missing files or insufficient permissions must be handled properly by the server. The response the server sends back mirrors the request structure: a status line (protocol version, a three-digit status code, a reason phrase), response headers (Content-Type, Content-Length, Connection, ...), an empty line, and then the body — which can be HTML, JSON, plain text, or binary data; when Connection is close the connection ends after the body, otherwise it stays open for reuse. The echo script bundled with the framework (written in bash) prints back the request method, parameters, environment variables, and the date — your acceptance prototype once things work.

### 2. Official Requirements

The command-line interface is httpd [port], listening on the given port (8080 by default), multithreaded for concurrently arriving HTTP requests. Three hard requirements:

- Serve URLs starting with GET /cgi-bin/: invoke the CGI program and return its dynamic content; return 404 when the path is illegal or the script does not exist; return 500 when the CGI program fails to execute. A status code the CGI program itself emits (403, say) must be forwarded to the client as-is and recorded in the log;
- Concurrently arriving requests should be accepted promptly and processed as parallel as possible, but no more than 4 requests may execute in parallel — during judging, CGI scripts may run for a long time; requests beyond 4 must queue somewhere instead of hogging all execution slots;
- Print the log to standard output in the order requests arrived, with an fflush after every line. Use the log_request function provided by the framework, which formats:

```c
printf("[%s] [%s] [%s] [%d]\n", timestamp, method, path, status_code);
```

Correctness has two tiers. Easy: parse URLs correctly, pass the environment variables REQUEST_METHOD and QUERY_STRING, and return the CGI output. Hard: under concurrent load with CGI scripts whose processing times differ wildly, the log must still appear in arrival order with correct status codes — note that arrival order is not completion order; a request that arrived first may finish last, so the log must be buffered until it is that request's turn. The response status codes involved:

| Code | When it appears |
| --- | --- |
| 200 | the CGI program executed normally and printed a complete response |
| 404 | illegal path, or the CGI script does not exist |
| 500 | the CGI program failed to execute |
| 403 and others | a status code emitted by the CGI program itself, forwarded as-is |

### 3. Why This Lab Cannot Be Judged In-Site

The program for this lab must listen on a TCP port and wait for outside connections to come in. In-site judging runs in a sealed container: the judge can only start your program inside the container and observe its standard output and exit status; it can neither reach the port it listens on from outside, nor easily simulate hundreds of concurrent TCP connections. So M7 has no in-site judging — like M6, it is a local lab: develop and test on your own machine and check yourself against the standards on this page; official grading is done by the course Online Judge (git pull origin M7 to fetch the framework, make submit to submit, with tokens issued to your student email).

### 4. Doing It Locally, End to End

Step one: fetch the code and start the server.

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git   # clone the lab repo (once)
git pull origin M7                                 # fetch the M7 framework
# build inside the lab directory, then start the server:
./httpd 8080                                       # listen on port 8080
curl -i http://localhost:8080/cgi-bin/echo         # smoke-test the CGI path
```

After it starts, first visit any path under http://localhost:8080/ in a browser: the unmodified framework answers "Under construction" — your browser is talking to your very own web service, the first step into the Internet era. Then visit /cgi-bin/echo: you should see the request method, parameters, environment variables, and the date — the CGI path is now open.

Step two: read the framework. The core is handle_request, which treats the connection descriptor as an object you can read and write: recv to collect the request, assemble an HTTP/1.1 200 response, send it back, close:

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

send and recv are the socket flavors of read and write; the main function runs the socket/bind/listen/accept initialization loop. The renovation plan, in order: parse the request line and headers; for URLs starting with /cgi-bin/, fork a child, set the environment variables, execve the CGI program, and wire its standard output back to the connection through a pipe; cap the parallelism at 4 with a thread pool or a semaphore while keeping queued requests received; buffer the log so it appears in arrival order, flushing after every line. Before you call it done, check:

- Concurrency test: run several curls at once, with wildly different CGI execution times; verify the log order equals the arrival order and the status codes are right;
- Error paths: a missing script must yield 404; a CGI that exits nonzero must yield 500; a CGI that outputs 403 must reach the client as 403;
- Boundary test: the fifth concurrent request must be neither dropped nor allowed to push parallelism above 4.

### 5. AIGC Policy

The handout's own words are worth quoting: this lab is "just right" for a large language model — even the reference implementation was generated correctly by an LLM in one shot. But for the sake of learning, do not let an AI write the implementation for you. You may use AI to look up the CGI standards, to explain anything you do not understand, and to review your design; sockets, fork/execve, environment variables, and thread synchronization are exactly what the closed-book final examines — the value of calling and debugging them by hand far exceeds "getting it to run."
