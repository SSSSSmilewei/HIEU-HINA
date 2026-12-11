# Lecture 2: The Application Layer and Socket Programming

> These notes were compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

The previous lecture surveyed the Internet's skeleton: nodes, links, packets, and best effort. This lecture climbs the rest of the stack to the very top—the application layer: how processes on different machines find each other, what the operating system's interface to the programmer looks like, and how to use it to write your first network program (CS144's webget lab). It ends by introducing the protagonist of the whole course: the reliable byte stream abstraction.

## 2.1 What Application-Layer Protocols Need

The application layer is home to a crowd of applications: browsers talking to web servers, mail clients talking to mail servers, and DNS resolving names. Every kind of network communication is governed by an **application-layer protocol**, which answers four questions: which **types of messages** are exchanged (requests, responses); the **syntax** of each message (which fields, in what format); the **semantics** of each field (what it means and how to respond); and **when and how** processes send messages.

Before choosing a protocol, though, a more basic question: what does the application need from the transport service below? Different applications need wildly different things:

- **Reliable delivery**: files, email, and bank transfers must arrive exactly as sent; a video call that drops a frame or two is none the worse;
- **Throughput**: video streaming needs a minimum bandwidth guarantee; text messages and DNS lookups take whatever they get;
- **Latency**: calls and games care about milliseconds; nobody notices email arriving a few seconds late;
- **Security**: passwords and card numbers must be protected against eavesdropping and tampering.

No single transport service can please them all, so the Internet offers two extremes: **TCP** provides a connection-oriented reliable byte stream (plus congestion control, Lecture 4); **UDP** provides nothing more than minimal best-effort datagrams. The star of this course is TCP—webget, email, and bulk downloads all lean on it.

## 2.2 The Client-Server Model

Communication between applications is, at bottom, communication between two **processes** on two different machines. The most common arrangement is the **client-server model**: a **server** stays up around the clock, holds a fixed address, and serves many clients at once; a **client** initiates communication and goes away when done. Browser and web server, mail client and mail server—this is their shape. The two ends of a single TCP connection are not equals: one listens, one initiates, and that asymmetry is the protagonist of the next section's socket API. There is another architecture in which every machine acts as both client and server (peer-to-peer, e.g. BitTorrent), but this course does not pursue it.

## 2.3 Addressing Processes: IP Addresses and Ports

To deliver a message to a specific process on another machine takes two levels of address. The **IP address** locates the **host** in the Internet—for example, 171.64.65.14 in the IPv4 notation of four dot-separated 8-bit groups. The **port number** names, within that one machine, **which process (which socket) is to receive**: a 16-bit integer ranging from 0 to 65,535. A footnote in the official lab writeup supplies a ready-made pair: the numerical equivalent of the host name cs144.keithw.org is 171.64.65.14, and the numerical equivalent of the service name http is 80 (a TCP port number).

Famous services permanently occupy **well-known ports** (0–1023): http uses 80, https 443, smtp 25, DNS 53, ftp 21. The operating system uses port numbers to **demultiplex**: a machine has one IP address on one network card yet runs dozens of simultaneous connections—browser, chat, games; an arriving TCP segment is matched against the **four-tuple** (source IP, source port, destination IP, destination port) in its header, and the matching socket—thus the right process—receives it. The official exam question "you watch a lecture in one tab and browse a blog in another; why don't the segments cross over" tests exactly this.

## 2.4 The TCP Stream-Socket API

Two processes on two machines, unaware of each other, each hand their messages to their own operating system, and the network carries them across. Each side's "door" is a **socket**: the application sees only the socket—the sending process pushes messages out the door, the receiving process pulls them in. With TCP, the socket presents itself to the programmer as a **stream socket**: an ordinary file descriptor, like a file on disk, like stdin/stdout. The official lab's description is worth memorizing verbatim: once two stream sockets are connected, any sequence of bytes written into one will eventually come out the other, in the same order.

The Linux kernel hides all of TCP's machinery—the three-way handshake, acknowledgment and retransmission, flow control—behind five system calls:

```c
int fd = socket(AF_INET, SOCK_STREAM, 0);     // socket(): ask the OS for a stream socket
connect(fd, &server_addr, sizeof server_addr); // connect(): reach out to (IP, port)
write(fd, buf, len);                          // write(): push bytes into the stream
n = read(fd, buf, sizeof buf);                // read(): pull bytes out (blocks until data or EOF)
close(fd);                                    // close(): end the connection
```

Let's take the five calls one at a time:

- `socket()`: ask the kernel for a socket. At this point it has no address and no connection—just an endpoint waiting to be wired up;
- `connect()`: actively reach out to an (IP address, port). The kernel performs the TCP three-way handshake for you—during the packets' round trip across the network, this process is merely waiting for the call to return;
- `write()`: copies bytes into the kernel's send buffer and returns. It guarantees only "the kernel accepted them," not "the peer received them"—the bytes actually leave the machine later, asynchronously, at the kernel's discretion;
- `read()`: fetches bytes from the receive buffer; if the buffer is empty, it blocks. A return of zero bytes is a special signal—**EOF** (end of file): the peer has closed its side and the data has been drained;
- `close()`: closes your end. The kernel finishes sending what remains, then sends FIN as a farewell; the peer's next `read()` will see EOF.

One insight worth burning in now: `write()` returning does not mean your data has left the network card, and `read()` returning does not mean the data just arrived—an entire TCP protocol machine sits between the two sides of a socket. Lectures 3 and 4 will open that machine up; for now, trust it.

## 2.5 UDP in Brief

UDP hands applications the opposite extreme: the **datagram socket**. No connection, no handshake; each `sendto()` hands the kernel one complete datagram together with its (destination IP, port), and it is carried best-effort in one shot; the receiver's `recvfrom()` retrieves a complete datagram along with the sender's address. No ordering, no retransmission, no flow control—in exchange, minimal overhead and the shortest round trips. A single DNS query, live audio and video, multiplayer games: this is UDP's home turf.

Unreliability is not UDP's destiny—reliability can be built on top. An official exam question stages the perfect argument between two engineers. Engineer A proposes "TCP over UDP": the program generates its own TCP segments, TCP headers included, and writes them into a UDP socket; the OS encapsulates each in a UDP datagram and sends it. Engineer B objects: "TCP and UDP are opposites; if we want reliability we must use the kernel's TCP socket." The official answer: A is right. TCP is reliable because of end-to-end acknowledgments and retransmissions—machinery that runs happily over any best-effort carrier, UDP included. QUIC in the real world does precisely this (building reliable transport over UDP), and the second half of CS144 is exactly you building your own TCP over unreliable datagrams.

## 2.6 Parsing a URL

The input to the webget program is a URL. Take the example used in the official lab:

```
http://cs144.keithw.org/hello
```

Its three parts are visible at a glance: the **scheme**, `http`, names the protocol (and implies the default port 80); the **host** part, between the `//` and the third slash, is `cs144.keithw.org`; the **path** starts at the third slash and is `/hello`. The by-hand part of the official lab has you type these two pieces out separately—they will land in different fields of the HTTP request. The host may also be followed by `:port` to override the default; the examples in this lecture all use the default 80.

## 2.7 Writing an HTTP GET by Hand with telnet

HTTP is a text protocol: its messages are lines of readable characters. The official lab has you impersonate a browser and fetch a web page by hand. `telnet cs144.keithw.org http` opens a TCP connection to port 80, after which you type line by line (telnet turns your Enter key into carriage return plus line feed):

```
GET /hello HTTP/1.1
Host: cs144.keithw.org
Connection: close

```

The three lines mean: the request line `GET /hello HTTP/1.1` states the method GET, the path, and the protocol version; the `Host` header names the host—one server can host many websites on one IP address, and this field tells them apart; `Connection: close` declares that the connection ends after this one request, so the server will close its sending side right after replying, and the client will promptly see EOF. The **empty line** at the end is part of the request—it tells the server "headers end here." Note that HTTP requires every line to end with carriage return plus line feed (`\r\n`); in telnet the plain Enter key happens to do exactly that, but in a program you must write it out explicitly.

What the server sends back is the very same response your browser would receive—except the browser normally parses away the leading block of headers for you. Handing the whole conversation to a C++ program is the business of the next two sections.

## 2.8 The Format of HTTP Requests and Responses

HTTP messages follow a strict line-based format: a **request** consists of a request line, header lines, an empty line, and an optional body; a **response** consists of a status line, header lines, an empty line, and a body. Here is the full conversation from §2.7 (the request below, the response above it, with a stand-in body):

```
GET /hello HTTP/1.1
Host: cs144.keithw.org
Connection: close

HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 13

Hello, world!
```

The `200` in the status line is a **status code**: a leading 2 means success, 4 means the client erred (as in `404 Not Found`), 5 means the server erred. Finer classifications, caching, persistent connections, and the evolution into HTTP/2 and HTTP/3 wait until Lecture 7; for now, being able to read `200` suffices. `Content-Length` states the body's size in bytes and could be used to detect the end of the response; but webget need not parse it—`Connection: close` already promises that the server closes after sending, so **reading until EOF means the response is complete**.

## 2.9 webget: Your First Network Program

The formal task of Checkpoint 0: implement `get_URL(host, path)` in `apps/webget.cc`—fetch a page using the operating system's stream sockets, with no browser in sight. The skeleton is five steps:

```
void get_URL(host, path):
    1. create a TCPSocket
    2. connect() it to Address(host, "http")   -- "http" means TCP port 80
    3. write() the three request lines, each ending with \r\n, then the empty \r\n line
    4. repeatedly read() and print, until the socket reaches EOF
    5. close() the socket
```

Three hints from the official writeup, each one earned by predecessors' tears: every HTTP line must end with `\r\n`—plain `\n` or `std::endl` will not do; `Connection: close` is not optional—it buys you EOF, the signal that the response is complete; and **a single `read()` is not enough**—the response may arrive in several installments, so you must loop until EOF. The official writeup expects about eight lines in all. The grader will run your webget with a different hostname and path, so do not hard-code cs144.keithw.org into the program.

## 2.10 The Byte-Stream Abstraction: the ByteStream of Lab 0

Look back at the stream socket of §2.4: `write()` as often as you like, `read()` everything out in order, EOF for the peer after `close()`—this interface of "in at the writing end, out at the reading end, in order, with an ending" is the **reliable byte stream** abstraction. The Internet itself does not provide it: the network offers only best-effort datagrams. What stands at the two ends and manufactures the abstraction is TCP inside the hosts' operating systems.

The finishing task of lab 0 is to implement this very interface **in memory**, by hand. The official ByteStream interface has a writer side and a reader side:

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

The official lab stresses the semantics of the **capacity**: it bounds the bytes **resident in memory** (written but not yet read) **at any given moment**—it is **not** the length of the stream. A ByteStream with a capacity of one byte can carry a stream terabytes long—provided the writer pushes one byte at a time and may push the next only after the reader has consumed it. This is the embryo of **flow control**: the writer may advance only as the reader drains. The stream is finite: after the writer's `close()`, no more bytes enter, and once the reader has drained the buffer, it reaches the stream's end. One thread is enough—no locking required—and the official benchmark asks for throughput of at least 0.1 Gbit/s.

With this block in hand, the course's main line is complete: webget stands on the side that **uses** TCP (the kernel provides the byte stream for you), lab 0 rebuilds it in memory, and the later checkpoints take over "unreliable datagrams in, reliable byte stream out" from the kernel, as you implement TCP yourself. The next lecture lays the foundation: the principles of reliable transport on top of best effort.
