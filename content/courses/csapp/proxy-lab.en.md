> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Guide: A Concurrent Web Proxy (Optional)

Proxy Lab is one of the capstone labs of 15-213: write a web proxy in C—the browser sends requests to it, and it forwards them to the real web server on the browser's behalf and relays the responses back. The lab comes in two steps: first a 'serial version'—serving one connection at a time, closing the minimal HTTP loop (read request, parse, forward, relay); then an upgrade to a 'concurrent version'—serving many connections at once with processes or threads. It is the practical endpoint of Lectures 21–22 (network programming): sockets, HTTP message parsing, and the concurrency models of Lecture 23 all converge here.

This lab is optional: the site does not judge it, and it needs a local Linux environment (real network access and the official test scripts). This page covers the protocol essentials, the implementation route, the official self-test method, and the pitfalls—following it you can finish the lab locally. This page runs one notch leaner than the other lab pages, yet the protocol details, the concurrency models, and the self-test methods are all here. The official writeup also has a third part, 'the caching proxy'—not covered here; challenge it after the concurrent version works.

Why it is optional: first, it needs real networking and local scripts, which the site cannot judge; second, its core skills—sockets and concurrency models—were already drilled in the Shell Lab and Malloc Lab, so this is a 'combined move' rather than a new technique. But for students heading toward systems work it is the lab closest to real engineering—finish it and you will see that so-called 'gateways', 'reverse proxies', and 'packet sniffers' are not essentially different from your three hundred lines.

### 1. HTTP in Brief: The Minimum Protocol Knowledge

HTTP is a protocol of 'one line of human-readable text + headers + optional body', and the first text-based network protocol you meet in this course—less cryptic than machine code; you can read its messages with your eyes. A request-response exchange looks like this (in real bytes, every line ends with carriage return plus line feed):

```text
request (browser -> proxy):
  GET http://www.example.edu/home.html HTTP/1.1     <- request line
  Host: www.example.edu                            <- headers, one per line
  User-Agent: Mozilla/5.0 ...
                                                    <- empty line: headers done

response (proxy -> browser, relayed from server):
  HTTP/1.0 200 OK                                  <- status line
  Content-Type: text/html
  Content-Length: 1256
                                                    <- empty line
  <html> ... 1256 bytes of body ... </html>
```

The proxy needs only three pieces of protocol knowledge: the syntax of the request line's three fields (method, URI, version); the empty line that terminates the headers; and the two rules for response-body length (Content-Length, or read till the connection closes). Everything else—browser negotiation, cookies, content encodings—the proxy may ignore: it is only a faithful porter. That also explains why the bulk of this lab's code lives in parsing and rewriting rather than protocol handling.

### 2. Three Socket Calls and Robust I/O

Each side of the proxy uses one set of socket calls; the whole combination fits in this table (the writeup's `csapp.c` wraps them for you):

| Function | What it does | Who calls it in the proxy |
| --- | --- | --- |
| `open_listenfd(port)` | Create a listening socket; bind + listen | main, once |
| `accept(listenfd, ...)` | Block until a browser connects; return the connection descriptor | main, in a loop |
| `open_clientfd(host, port)` | Open a TCP connection to the real server | per request, when forwarding |
| `rio_readlineb` / `rio_readnb` | Robust I/O: not fazed by signal interruption; reads by line / by bytes | reading requests, receiving responses |
| `rio_writen` | Guaranteed full write | forwarding and relaying, throughout |

Why 'robust' matters: raw `read`/`write` may return short or get interrupted by signals on slow networks, and a byte porter must never mistake 'read some' for 'read all'. The `rio_*` family smooths all those edges, and its three modes—read a line, read n bytes, write everything—map one-to-one onto the three reading patterns of HTTP. The serial main loop is accordingly short:

```c
listenfd = open_listenfd(port);
while (1) {
    connfd = accept(listenfd, ...);       /* one browser connection */
    handle(connfd);                        /* parse, forward, relay   */
    close(connfd);
}
```

Finally, pin the three reading postures and their three HTTP counterparts into one table; when writing the handler, match them seat by seat:

| HTTP situation | The right read | Why |
| --- | --- | --- |
| Request line, each header line | `rio_readlineb` line by line | the message is line-organized, lines end with CRLF |
| Body when `Content-Length` exists | `rio_readnb` for fixed bytes | the length is known; a short read would hang |
| Body bounded by connection close | `rio_readnb` in a loop until it returns 0 | EOF is the only terminator |

### 3. The Goal: A Serial Web Proxy

To the browser the proxy is a server; to the real server the proxy is a client. The serial `main` is one infinite loop: `open_listenfd` listens on a port, `accept` waits for a connection, the proxy handles that connection's requests to completion, closes it, and waits again. Handling one request means completing a five-stage pipeline from read to write:

1. Read the request line: it looks like `GET http://host:port/path HTTP/1.1`—requests addressed to a proxy carry an absolute URI with scheme and hostname, the marker that 'this request is meant for the proxy'.
2. Read the headers: one `Name: value` per line, terminated by an empty line (a lone `\r\n`).
3. Parse the URI: split out host, port (default 80), and path (default `/`).
4. Rewrite and forward: open a client connection to `host:port`, rewrite the request line into relative-path form, add the headers a proxy should send, and dispatch the request to the real server.
5. Relay the response: read the server connection through to EOF byte for byte, write it verbatim back to the browser, then close both.

The request-line rewrite is the crux of this lab. The browser sends the proxy an absolute URI; the proxy must send the server a relative one—servers only understand `/path`. Before and after:

```text
browser -> proxy:
  GET http://www.example.edu:8080/home.html HTTP/1.1

proxy -> server (connection to www.example.edu:8080):
  GET /home.html HTTP/1.0
  Host: www.example.edu:8080
  Connection: close
```

The minimal header rules: the proxy itself sends the `Host:` header (required by HTTP/1.1) and declares `Connection: close` to the server—'disconnect once this response completes'; connection-management headers from the browser's request (`Connection`, `Keep-Alive`, ...) are never forwarded. Other headers (User-Agent, etc.) are forwarded or filled with defaults per the writeup's list—follow the checklist in the official `proxylab.pdf` for exactly which. HTTP/1.0 is the writeup's mandated outbound version: simple, and it spares you chunked transfer encoding.

'When is the response done?' is the core question of the relay stage, with two legitimate boundaries: first, the response headers carry `Content-Length`, and you are done after that many bytes; second, the server simply closes and `read` returns 0. The serial version can live on 'read to EOF' alone (since you declared `Connection: close`), but the caching version requires both. Two URI corner cases too: substitute `/` when no path is present (the trailing-slash case); take the port when written, default to 80 otherwise—parse once, hardcode nowhere else. A relay-stage tip: read the response headers line by line and forward them verbatim (the proxy need not understand them) until the empty line; then move the body per the boundary rules above—fixed length or EOF—using `rio_writen`. The two-phase 'headers by line, body by bytes' treatment is the least error-prone shape.

Draw one complete request as a timeline and all six steps become obvious; coding against the timeline, which connection to open and which descriptor to close at each step never gets confused. Sketching the data flow over this diagram before coding is the anchor that keeps the implementation from tangling:

```text
browser            proxy                        server
   |  TCP connect     |                              |
   |----------------->|                              |
   |  GET (abs URI)   |                              |
   |----------------->|   TCP connect                |
   |                  |----------------------------->|
   |                  |   GET /path (rel) + headers |
   |                  |----------------------------->|
   |                  |   response bytes ... to EOF  |
   |                  |<-----------------------------|
   |  response bytes  |                              |
   |<-----------------|                              |
   | close            | close both                   | close
X---|                 X------------------------------X--------
```

The fastest way to learn the protocol is to 'watch others speak': `curl -v` on any site prints the request line, headers, and response status to your terminal. Lay curl's headers side by side with what your proxy forwards and fill in the gaps—far more efficient than reading the RFC. One open-book note: curl sends a dozen-plus headers while the writeup requires your proxy to handle only a small subset—do not be intimidated by the volume. Then run `curl -v` through your own proxy (`-x` plus `-v`) and watch the before-and-after of the rewritten messages; it amounts to a protocol-level unit test of your implementation.

### 4. The Concurrent Version: Serving Many Connections at Once

A serial proxy serves one browser at a time: others queue at `connect`, waiting until the active connection closes. There are two upgrade routes, both accepted by the official writeup:

- Multiprocess (fork): after `accept` returns, `fork` a child to handle the connection while the parent loops back to wait for the next one. Two disciplines matter: children must be reaped when they exit (a `waitpid` loop in a `SIGCHLD` handler, or simply `signal(SIGCHLD, SIG_IGN)` and let the kernel do it), and every socket descriptor must be closed when done—including the parent's copy of `connfd`, or you leak slowly.
- Multithreaded (prethreaded): spawn N threads up front; each thread calls `accept` itself (sockets may be safely accepted concurrently on Linux), or the main thread accepts and hands the `connfd` to an idle thread. Threads share the address space, saving process overhead, but require that you call only thread-safe functions (the `rio_*` family in the writeout's `csapp.c` is safe).

Whether concurrency actually works is judged by behavior, not code shape: open two browser tabs loading two slow pages simultaneously (or run two concurrent `curl`s)—the serial version stalls one of them; the concurrent one should flow smoothly for both. The official test scripts do exactly this with concurrent small requests. Fork or threads? The writeout accepts both; as engineering intuition goes: fork when connections are few and you want isolation (separate address spaces, mistakes do not trample each other), threads when connections are many and throughput matters—but you just practiced process management in the Shell Lab, so the fork version gets you moving faster.

```c
while (1) {
    connfd = accept(listenfd, ...);
    if (fork() == 0) {            /* child: handle one connection */
        close(listenfd);          /* child never listens            */
        handle(connfd);
        close(connfd);
        exit(0);                  /* dies immediately: SIG_IGN reaps */
    }
    close(connfd);                /* parent does not use it         */
}
```

The four comments in the skeleton are the four disciplines: the child closes the listening descriptor (it does not listen), the child exits immediately after handling (with `SIG_IGN` doing the reaping), and the parent closes its copy of the connection descriptor at once (the parent never touches the connection). The thread version has the same shape, swapping `fork` for `pthread_create` and the 'close listenfd' discipline for 'shared data needs locks'.

### 5. Self-Testing: Official Scripts and curl

The official handout ships a grading toolkit (`driver.py`, `nop-server.py`, `port_for_user.tmp`, plus trace files for both the basic and concurrency sections). Local flow: unpack, `make`, run your proxy on the port the writeup assigns, then run the driver. Command cheat sheet:

```bash
tar xf proxylab-handout.tar
make
./proxy <port> &                 # run your proxy on the assigned port
./driver.py                      # official basic + concurrency tests
```

The driver's two trace groups work roughly like this: the basic group sends requests one by one and checks the bytes your proxy emits against expected responses; the concurrency group opens several connections at once and tests that your proxy does not serialize them. For a manual smoke test nothing beats `curl`'s `-x` flag—a ready-made client that 'uses an HTTP proxy as its springboard':

```bash
curl -x localhost:<port> http://www.example.edu/
curl -vx localhost:<port> http://www.example.edu/home.html   # -v shows the exchange
```

You can also point a browser straight at the proxy (set it as the system proxy to `localhost:<port>`); seeing pages load normally is the plainest acceptance test. When debugging, echoing each received request line to stderr inside the proxy is the first tool for hunting parse and rewrite bugs—keep stdout clean so it never mixes with response bytes. Silence all debug output before running the driver, or the byte comparison will swallow your debug lines.

### 6. A Local Debugging Toolbox

Three small tools save most debugging time. First, `ss -ltnp` (or `lsof -i`) for ports—'is my proxy not running, or is the port taken?' is settled at a glance. Second, `telnet localhost port` for hand-crafted requests—no browser, no curl: type the request line and headers yourself and watch your proxy respond line by line, the tightest loop for verifying parsing and rewriting. Third, `python3 -m http.server 8000` starts a small content-controlled local server—use it as your 'real server', breakpoint-step both sides of the proxy, and never depend on the outside network.

### 7. Common Pitfalls

- Ignoring what `Connection: close` means: declaring close to the server yet trying to reuse the connection, or not closing the browser side—the browser hangs waiting for EOF, showing up as 'page spinner never stops'.
- Implementing only one response boundary: reading to EOF suffices for the serial version, but a different server behavior exposes it; know both boundaries (Content-Length, peer close).
- The trailing-slash / empty-path case: both `http://host` and `http://host/` are legal; always emit `/` when forwarding, or you produce malformed request lines like `GET  HTTP/1.0`.
- Forgetting the default port 80: `http://host/path` has no port; handing an empty string as the port to `open_clientfd` fails instantly.
- Splitting on `\n` and leaving the `\r` at the value's end: Host-header comparisons then fail silently.
- Losing the proxy's own `Host` header in the rewrite, or passing the browser's `Connection: keep-alive` through—the server keeps the connection alive and your 'read to EOF' never arrives.
- The fork version not reaping children (zombie pileup), or forgetting to close `listenfd` in children / `connfd` in the parent—a slow descriptor leak until 'too many open files'.
- The thread version calling non-thread-safe functions or sharing unprotected buffers—concurrency bugs hide until the driver presses on them.
- Writing 'read to EOF' as 'read one line': an HTTP response is many lines; EOF marks the end, not the first empty line.
- Port already in use: the driver expects the proxy on the assigned port; before switching, make sure a leftover proxy process is not squatting on it.
- Over-thinking multiple requests per connection: both writeout versions are 'one request per connection' by design—handle it and close; do not sign up for HTTP/1.1 pipelining.
- A parser with no method guard: the writeout only requires GET, but a blunt 'ignore the method and forward' fails traces mysteriously—state 'GET only' explicitly.

### 8. Self-Check Checklist

- Serial version: `curl -x` fetches a full static page (text and images, byte for byte).
- Headers follow the writeup's list: always send `Host` and `Connection: close`; never forward the browser's connection-management headers.
- URI trio (host, port, path) each have boundary tests: no port, no path, port other than 80.
- Concurrent version: two simultaneous `curl`s do not block each other; the driver's concurrency traces all pass.
- The fork version shows no zombies in `ps`; the thread version leaks no descriptors (count with `ls /proc/<pid>/fd`).
- No code path forwards 'connection-reuse' headers from the browser side to the server.
- You hand-sent one request via `telnet` and received the proxy's correctly rewritten response—parsing and forwarding verified in isolation.
- For both response boundaries (Content-Length, peer close) you can name which one your implementation takes.

The official writeup `proxylab.pdf` and the handout are in this lab item's resources. With the concurrent version done, you own a working slice of HTTP infrastructure; the next step, the caching version, adds just three small pieces—cache keys, timeouts, and a replacement policy—replaying the ideas of Cachelab on the network stage. As the course finale, this lab chains together all of Lectures 21–25—finish it and you get a complete bodily feel for 'what did this systems course teach'.
