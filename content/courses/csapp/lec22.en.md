> These lecture notes were prepared by the HINA Association based on the official CMU 15-213/18-213 Fall 2015 slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and worked examples are copyrighted by the original course staff and the textbook authors, and are used for non-commercial learning within our school only.

## Lecture 22: Network Programming II

The experiment at the end of the last lecture exposed the serial server's fatal weakness: if one client connects and then sends nothing, the server blocks inside its rio_readlineb() while every other client waits. This lecture first presents three ways to build a concurrent server (one process per connection, one thread per connection, and single-process multiplexing with select), then covers the Web's basic protocol HTTP and the textbook's demonstration server Tiny, and finally previews proxies and the toolbox for debugging network programs.

### Why Concurrent Servers

The serial server's structure is "accept — serve until EOF — close — accept the next one." Its correctness is fine; the problem is utilization: when input arrives is unpredictable in network programs, and tying one flow of execution to one connection hands the whole server's time to its slowest client — the slow-client blocking problem. A real server must serve many clients at the same time.

The textbook gives three construction strategies: fork one process per connection; create one thread per connection; or use a single process that attends to all connections in turn via select.

| Approach | Execution flows | Shared state between connections | Main cost |
| --- | --- | --- | --- |
| Process-based | One process each | None (isolated address spaces) | fork and context-switch cost, clumsy IPC |
| Thread-based | One thread each | Everything | Must synchronize, race-prone |
| Multiplexed I/O | One process serves all | Everything | Explicit state machine, single flow |

### Approaches One and Two: Processes and Threads

The process-based recipe: after accept() returns a connected descriptor, the parent forks a child dedicated to that connection and immediately goes back to waiting for the next one. The core loop looks like this (the SIGCHLD handler reaps children with waitpid() to avoid zombies, as covered in Lectures 14–15):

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

The easiest thing to overlook and the most fatal is the two close() calls: after fork, both the listening and connected descriptors exist in both parent and child; the parent must close its connfd, the child must close listenfd, or the descriptors never get released, the file-table entries stay occupied, and connections never truly close. The rule: after fork, parent and child each close the copy they do not need.

The thread-based recipe swaps fork for pthread_create, avoiding the cost of duplicating an entire address space, but importing the synchronization problems that come with sharing:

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

Mind the parameter-passing trap: pthread_create accepts a single void *, and since multiple threads start concurrently you must never pass the address of the stack variable connfd — the stack variable gets rewritten by the main loop while threads still read it. The idiom is to stuff the descriptor into a small malloc'd block and pass a pointer to it; the thread extracts the value and immediately frees the block. The thread first calls pthread_detach(pthread_self()) to put itself into the detached state so its resources are reclaimed automatically at exit, sparing the main thread from joining each one.

### Approach Three: Multiplexed I/O with select

The third idea inverts the first two: instead of starting one flow of execution per connection, let a single flow watch all descriptors at once and serve whichever one is ready — event-driven programming. select() is the most basic interface: the programmer assembles the descriptors that should be watched for reading into an fd_set bitmap and hands it to the kernel; select() blocks until any of them becomes readable, rewrites the bitmap to indicate which ones are ready this round, and returns the count of ready descriptors. The macros FD_ZERO/FD_SET/FD_CLR/FD_ISSET add, remove, and test bits in the bitmap.

The entire state of the event-driven echo server lives in one pool structure: read_set holds all descriptors being watched, the clientfd array holds each connection's descriptor, and the clientrio array gives each connection its own Rio buffer — the "one buffered state per connection" idea:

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

The main loop puts both the listening descriptor and every connected descriptor into the read set and hands the whole set to select:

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

add_client() finds a free slot in the pool and records the new connection; check_clients() scans all connected slots, and for each one set by FD_ISSET reads a line with rio_readlineb() and writes it back with rio_writen(), clearing the slot on EOF. It must be "read a line, echo a line" rather than "read until EOF then echo everything": with only one flow of execution, write back exactly what read returned, because any connection may pause for input at any moment. This server is at heart a state machine: each connection's state is "how many bytes its buffer has accumulated," and the program advances every connection's state event by event, with no blocking waits.

Of the three approaches, event-driven avoids process/thread creation and context switches, keeps all state in one table that is easy to inspect while debugging, at the cost of control flow that is no longer a straight line but callbacks and state transitions — and a single flow cannot use multiple cores. Modern high-performance servers (nginx, Redis, and friends) walk exactly this path, using the more efficient epoll on Linux.

### Web Basics: HTTP

Web content consists of objects tagged with MIME types (text/html, image/jpeg, and so on); every object has a unique name, its URL, of the form http://www.cmuhina.org:80/home.html — protocol, hostname, port, and path. The browser (client) and the Web server speak HTTP: one HTTP transaction equals a request from the client and one response from the server.

The first line of a request is the request line: the method (GET fetches content, POST submits a form), the URI, and the protocol version; then follow "header: value" lines, and a blank line ends the request; methods like POST append an entity body after the blank line. The response likewise consists of a status line (version, status code, phrase), header lines, and content after a blank line:

```text
GET /index.html HTTP/1.1
Host: www.example.com
User-Agent: hina-notes/1.0

HTTP/1.1 200 OK
Content-type: text/html
Content-length: 1256
```

| Status code | Meaning |
| --- | --- |
| 200 | OK, content attached |
| 301 | Moved permanently, new address in the Location header |
| 404 | No such resource |
| 501 | Server does not implement the method |

Content comes in two kinds: static content is a file that the server sends verbatim; dynamic content is generated on the spot by running a program — the browser and the server see no difference, both speak only HTTP messages.

### The Tiny Web Server

Tiny is the textbook's roughly four-hundred-line demonstration Web server — small but complete, and required reading before the Proxy Lab. Its main loop keeps the echo-server skeleton (open_listenfd + accept); the difference is that each connection is handed to doit():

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

Three steps deserve attention. First, read_requesthdrs() reads header lines one by one until the blank line — if you start responding before the headers are consumed, both client and server end up in a garbled state; this is the step beginners most often forget. Second, parse_uri() checks whether the URI contains cgi-bin: without it, the URI is translated into a local file name (static); with it, the program name and the argument string are split apart (dynamic). Third, stat() checks existence and type: a miss returns 404; a regular file goes static, everything else dynamic.

serve_static() ships the file with three system calls: open() to open it, mmap() to map the whole file into the server's address space (the kernel reads the file into memory pages for you), and write() to send it all to the connected descriptor in one shot, then munmap() to unmap. The MIME type comes from a small table keyed on the file suffix (html maps to text/html, gif to image/gif, and so on):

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

serve_dynamic() outsources content generation to a CGI program (Common Gateway Interface): fork a child, load the CGI arguments into the environment variable QUERY_STRING, redirect the child's standard output onto the connected descriptor with dup2(), and execve the program; the parent waits with waitpid(). The CGI program therefore never touches networking — it just prints to stdout, and what it prints becomes the body of the HTTP response:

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

### Proxies and the Debugging Toolbox

A proxy stands between clients and the real server: to the client it is a server, and to the real server it is a client. The Proxy Lab implements a proxy that forwards requests to Tiny, starting serial and later upgraded to concurrent; the two fundamental skills are parsing (splitting "port + URI" into hostname, port, and path) and forwarding (issuing the request to the real server as a client and relaying the response verbatim). This lecture gives only the concepts; the implementation belongs to the lab.

Debugging network programs has a handy toolbox. telnet lets you write HTTP by hand: connect to port 80, type the request line and headers line by line, and watch the server respond — the most direct way to verify whether the server understands the protocol at all:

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

netstat lists every socket on the machine with its state (listening, established, TIME_WAIT, and so on), answering "is the server actually bound to the port, and how many connections are piling up" at a glance. The packet analyzer Wireshark shows every byte in flight; bring it in when the protocol layer behaves strangely (half packets, merged packets, reordering). The suggested order: telnet to verify protocol behavior, netstat to verify connection state, and Wireshark last to look at bytes.

### Summary

- A serial server is hostage to its slowest client; the concurrent options are one process per connection, one thread per connection, and single-process select-based event driving.
- The fork recipe requires each side to close its surplus descriptor; the thread recipe passes the descriptor through malloc'd memory and detaches itself.
- select watches all descriptors at once via an fd_set bitmap; the event-driven server gathers each connection's state into one pool table and is at heart an explicit state machine.
- An HTTP transaction equals a request (request line + headers + blank line [+ entity]) and a response (status line + headers + content); GET/POST, 200/404, MIME types.
- Tiny's pipeline: doit dispatches, read_requesthdrs consumes headers, parse_uri decides static or dynamic, stat checks the file; static uses open + mmap + write, dynamic uses CGI: fork + environment variable + dup2 + execve.
- A proxy plays a different role on each side; the debugging order: telnet for protocol, netstat for connections, Wireshark for bytes.
