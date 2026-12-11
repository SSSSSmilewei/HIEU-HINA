> These lecture notes were prepared by the HINA Association based on the official CMU 15-213/18-213 Fall 2015 slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and worked examples are copyrighted by the original course staff and the textbook authors, and are used for non-commercial learning within our school only.

## Lecture 21: Network Programming I

Up to this point the course has been about what happens inside one machine. From this lecture on, we widen the view to multiple hosts: network programming is the study of how processes running on different machines communicate. We first look at the structure of a network (Ethernet, the Internet, the protocol stack), then distill the model programmers care about (clients and servers, sockets, the TCP byte stream), and finally assemble the parts into a complete, runnable pair of TCP echo programs.

After this lecture you should be able to answer: through which layers and devices does data travel from one host to another? Why must the port number be converted to network byte order with htons()? What exactly does accept() do, and where does the three-way handshake happen?

### What a Network Is: From Ethernet to the Internet

A computer network is a set of hosts connected by communication links and packet-switching devices; the classic description is "a collection of interconnected autonomous systems": every host is an independent computer running its own protocol stack, and the network only moves data from one end to the other. To learn network programming, first separate the rules of the moving from the details the mover cannot see.

#### Ethernet: The Bottom Layer of the LAN

At the very bottom sit local-area network (LAN) technologies; the dominant one today is Ethernet: a switch connects several hosts, the unit of transmission is the frame, and a frame consists of a header (holding destination and source MAC addresses) and a payload. Every Ethernet adapter ships with a globally unique 48-bit MAC address; switches learn "which MAC appears on which port" and forward each frame to the right port.

Ethernet solves communication within one segment only. It does not know the data is ultimately headed for another machine in another building — what stretches a segment into a world-wide fabric is the IP layer above it.

#### The Internet: Gluing Networks Together with IP

The name Internet comes from internetwork, a network of networks: a uniform addressing and forwarding scheme stitches together countless independent Ethernet segments. Every host owns an IP address (32 bits for IPv4, conventionally dotted decimal such as 128.2.234.216); the devices that connect multiple networks and forward packets for a living are routers, which look up routing tables by the prefix of the destination IP address and move each packet hop by hop toward the destination.

IP provides a connectionless, best-effort service: each packet is routed independently, and the network guarantees neither ordering nor delivery nor uniqueness. This unreliability is deliberate: keep the core of the network minimal and push error recovery out to the edge hosts — which is precisely why TCP exists.

| Layer | Reach | Address | Forwarding device |
| --- | --- | --- | --- |
| Ethernet (link layer) | One LAN segment | 48-bit MAC | Switch |
| Internet (network layer) | Worldwide | 32-bit IP | Router |

When sending data: the application writes data, the transport layer splits it and stamps port numbers on it, the IP layer adds an IP header, and the link layer wraps a frame and hands it to the switch; the receiver strips the headers in the reverse order. This "each layer knows only the one below" structure is the protocol stack.

### The Protocol Stack: Layering and Encapsulation

The protocol stack divides networking into layers: each layer provides a well-defined service to the layer above and uses the services of the layer below; the agreement between peer layers is called a protocol. Programmers mostly deal with the application and transport layers, but two more layers are doing the hauling underneath:

| Layer | Responsibility | Representative protocols |
| --- | --- | --- |
| Application | Application semantics: requests, documents, sessions | HTTP, SSH, DNS |
| Transport | Process-to-process end-to-end delivery | TCP, UDP |
| Network | Host-to-host packet forwarding | IP |
| Link | Frame transfer between neighboring nodes | Ethernet |

Swapping the implementation of one layer (say Wi-Fi for a cable) without touching the others is exactly the benefit of layering. Encapsulation is the physical form of layering: on the way down each layer treats the data handed from above as an opaque payload and prepends its own header; on the way up headers are stripped one by one. The kernel implements the transport layer and below, so applications see nothing but a byte stream to read and write.

### The Client-Server Model

The most common organization of network applications is the client-server model: the client initiates a request, and the server waits passively, processes the request, and sends back a response. One server serves a great many clients over its lifetime, while each client interacts with a server only briefly; this one-to-many shape underlies the Web, databases, mail, and game backends alike.

The two sides play different roles: clients run on the user's desktop or phone, and the user decides when to fire a request; servers sit in machine rooms with stronger resources and listen on a port from boot. The active-versus-passive difference shows up directly in how the socket API is used: the client calls connect(), the server calls bind(), listen(), and accept().

To find a server, a client needs two coordinates: a hostname identifying which machine (such as www.cs.cmu.edu, translated into an IP address by DNS), and a port identifying which service on that machine (such as 80).

### Sockets and Ports

A socket is an endpoint of a connection, made of an IP address plus a 16-bit port number, written IP:port. A TCP connection is uniquely identified by the pair of its endpoints, the socket pair: (client IP : client port, server IP : server port).

A port number identifies one service process on the host: when a TCP segment arrives, the kernel looks up the destination port, finds the matching socket, and hands the data to the process listening on it. Ports 0 through 1023 are the well-known ports, assigned to standard services:

| Port | Service | Purpose |
| --- | --- | --- |
| 22 | SSH | Encrypted remote login |
| 25 | SMTP | Mail delivery |
| 80 | HTTP | The World Wide Web |
| 443 | HTTPS | Encrypted World Wide Web |

The client's port is not the programmer's concern: at connect() time the kernel automatically picks an unused port from the ephemeral range (usually above 1024). The server's port is a public address; the client's port is a one-time seat number.

### TCP and UDP

The transport layer offers applications two services. UDP (User Datagram Protocol) is a connectionless datagram service: sendto() sends one datagram, recvfrom() receives one, and each is independent; there is no guarantee of arrival or ordering — like mailing a plain postcard, cheap and direct, and if it gets lost, so be it.

TCP (Transmission Control Protocol) is a connection-oriented reliable byte stream: after connect() establishes the connection, both sides each own a full-duplex pipe of bytes; bytes written by write() on one end are guaranteed to appear in order, without loss or duplication, at the other end's read(). Acknowledgments and retransmission, sequence numbers, flow control, and congestion control are entirely hidden in the kernel, leaving the programmer with the single abstraction of a reliable byte stream.

| Dimension | TCP | UDP |
| --- | --- | --- |
| Connection | Three-way handshake first | Connectionless, just send |
| Delivery | Reliable, ordered, no message boundaries | Best effort, datagrams keep boundaries |
| Fits | Web, mail, file transfer | Streaming, gaming, DNS lookups |

Establishing a TCP connection is the three-way handshake: the client sends a SYN, the server answers with a SYN-ACK, and the client returns an ACK. The handshake is done entirely by the kernels at both ends; the application programs never take part. When a client calls connect(), its kernel sends the SYN and blocks until the handshake completes; once the server calls listen(), its kernel completes handshakes on its behalf with every client that comes knocking and queues the established connections. Therefore the exact semantics of accept() is "take an already-established connection from the queue"; it plays no role in the handshake.

accept() returns a brand-new connected descriptor, distinct from the listening descriptor: the listening descriptor does one job its whole life (receive connection requests), while every accepted connection owns its own connected descriptor — the basis for serving many connections at once, whose recipes come in the next lecture.

### The Socket Interface and Address Structures

The socket interface is a family of system calls, released with BSD Unix and now the de facto standard. Its philosophy matches Unix file I/O: first obtain a descriptor, then read and write on it.

| System call | Who calls it | What it does |
| --- | --- | --- |
| socket() | Client and server | Create a socket, return a descriptor |
| connect() | Client | Actively initiate the connection, trigger the handshake |
| bind() | Server | Bind the socket to an address (IP:port) |
| listen() | Server | Mark the socket as listening |
| accept() | Server | Take an established connection, return a new descriptor |

The three arguments of socket() — address family AF_INET, type SOCK_STREAM, protocol 0 — say "give me an IPv4 TCP socket". The client takes the descriptor and moves on to connect(); the server instead calls bind(), then listen(), then accept() — the server's three-step routine.

#### sockaddr: A "Generic" Address Structure

The socket interface uses one generic struct, sockaddr (two fields: the protocol family sa_family plus 14 bytes of address data), as the "common parent" of all address types; each protocol family defines its own concrete structure (sockaddr_in for IPv4), and pointers are uniformly cast to (SA *) when passed (SA is the textbook's abbreviation for struct sockaddr). The IPv4 address structure is defined below:

```c
struct sockaddr_in {
    short          sin_family;   /* AF_INET */
    unsigned short sin_port;     /* port, network byte order */
    struct in_addr sin_addr;     /* IP address, network byte order */
    unsigned char  sin_zero[8];  /* unused padding */
};
```

Note the comments: sin_port and sin_addr must be in network byte order. Network byte order is defined as big-endian (most significant byte at the lowest address), while x86-64 is a little-endian machine — the same two bytes in memory read as completely different numbers under the two interpretations. The kernel copies these fields verbatim into segment headers, and the header format is a worldwide agreement, so they must be converted with htons()/htonl() before filling. Forgetting the conversion is the classic bug: to listen on port 5000 (0x1388), you stuff the integer 5000 into sin_port in little-endian; the network reads it big-endian as 0x8813, which is 34835 — and no client will ever reach your server on 5000. An IP address in C is a 32-bit integer (in_addr); inet_pton()/inet_ntop() convert between it and the dotted-decimal string, though day-to-day code rarely uses them directly — getaddrinfo(), next, already folds the conversion in.

#### DNS and getaddrinfo()

What people remember are hostnames such as www.cs.cmu.edu; the service that translates hostnames into IP addresses is the Domain Name System (DNS). The old interface gethostbyname() is obsolete: it stores results in a static buffer (not reentrant, not thread-safe) and speaks IPv4 only. The modern interface getaddrinfo() is thread-safe (results are dynamically allocated), supports IPv4 and IPv6 at once, and translates "hostname + service name or port" into a linked list of addrinfo records, each embedding a ready-to-use sockaddr, the address family, and the socket type — feed them straight into socket() and connect().

getaddrinfo() returns a list because one hostname may map to several addresses (multiple interfaces, IPv4 alongside IPv6): walk the list and try one after another until some address connects; when done, you must call freeaddrinfo(). The second argument can be a service name or a numeric string; the hints struct further narrows the family and socket type.

### A Complete Example: TCP Echo Client and Server

All the parts are ready; time to assemble the machine. The textbook wraps "create a client socket and connect" into open_clientfd() and "create a server listening socket" into open_listenfd(), hiding every getaddrinfo detail inside; both work for IPv4 and IPv6 alike.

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

open_clientfd() takes a hostname and a port string and returns a descriptor that is already connected to the server; on failure it returns -1. Read it block by block: hints declares TCP wanted, the port interpreted numerically, and only families usable on this host; after getaddrinfo() returns the candidate list, for each candidate call socket() to get a descriptor and then connect() to try, breaking out the moment one connects; if connect() fails you must close() before trying the next — descriptors are a resource, and leaking them eventually leaves the process unable to open anything. Only when every candidate fails does it return -1. This is the robust client template that tolerates many addresses per name.

With it, the echo client's main program is short: parse the hostname and port from the command line, call open_clientfd() to get the descriptor, and wrap it into a buffered robust I/O stream with rio_readinitb(); the main loop reads a line from the keyboard with fgets(), sends the whole line with rio_writen(), reads the echoed line back with rio_readlineb() and prints it, until fgets() hits end-of-file, then close() and done. The skeleton matches Lecture 16's file I/O exactly: open_clientfd() plays "open", close() plays "close". Note that "write a line, read a line back" works only because the server echoes line by line and lines end with newline — TCP guarantees bytes in order, but a "line" is not a natural unit of a byte stream.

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

open_listenfd() takes only a port and returns a descriptor that is already bound and listening. Three details: first, AI_PASSIVE says this is a server — pass NULL as the hostname and it returns wildcard addresses meaning "any local address", so bind() accepts connections arriving on any of the host's interfaces. Second, SO_REUSEADDR fixes the classic "Address already in use" error — after the server actively closes a connection, the port lingers briefly in TIME_WAIT, and without the option bind() fails when the server restarts. Third, bind() alone is not enough: listen() turns the "active" socket into a passive listening one and declares the queue depth; only when both are done is the server open for business.

The server main program holds the listening descriptor and enters a main loop that never returns:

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

accept() receives the client address into a sockaddr_storage — a struct big enough for any address family; the returned connfd is the connected descriptor dedicated to this connection. getnameinfo() is the mirror image of getaddrinfo(), translating a socket address back into "hostname + port" for logging. The echoing itself lives in echo(): loop over rio_readlineb() to read a line and rio_writen() to write it back until EOF; close(connfd) releases the connection's resources and the loop returns to the top for the next connection.

Both programs rely on csapp.c (the wrapper functions and the Rio package); compile them together and run. After it works, try one experiment: let one client connect and sit at the prompt, then connect a second client to the same port. connect() succeeds immediately — the handshake was done by the kernel and the connection sits queued — but the server never answers the second client: it is blocked inside echo() on the first connection. That is the fundamental limitation of the serial server, and exactly the problem the next lecture solves.

### Summary

- Ethernet and switches forward within a segment; IP and routers forward hop by hop across networks; delivery is connectionless and best-effort, and TCP restores reliability and ordering end to end.
- The protocol stack layers and encapsulates; the kernel implements the transport layer and below, and applications see only a byte stream.
- A TCP connection is uniquely identified by its socket pair; ports identify services, and well-known ports 22/25/80/443 are centrally registered.
- The three-way handshake is done by the kernels; accept() merely takes an established connection from the queue and returns a connected descriptor.
- sin_port and sin_addr in sockaddr_in must be in network byte order: call htons()/htonl() before filling them, or you will listen on a completely different port.
- getaddrinfo() replaces gethostbyname(): thread-safe, IPv6-ready, returning a traversable list of addresses; free it with freeaddrinfo().
- open_clientfd()/open_listenfd() are the foundation of every TCP client and server; the serial server serves one client at a time.
