# Lecture 7: DNS, TLS, HTTP, and Datacenter Networking

> These notes were compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

By this point, the lower half of the protocol stack is in place: an application hands a byte stream to TCP, which delivers it reliably with retransmission and congestion control, and IP carries each packet hop by hop to its destination. This lecture returns to the top of the stack to examine three pieces of infrastructure that applications actually use. The Domain Name System (DNS) translates human-friendly names into machine addresses; Transport Layer Security (TLS) encrypts, on top of TCP, a channel that is confidential, integrity-protected, and authenticated; and the Hypertext Transfer Protocol (HTTP) uses that channel to request and deliver web pages. We close with the datacenter network—the other network that carries all of this. The material corresponds to Chapters 8 (Security) and 9 (Applications) of the recommended course text (free online).

## 7.1 DNS: Turning Names into Addresses

Reaching a server by IP address suits machines but not humans: compare `128.112.136.35` with `www.cs.princeton.edu`. Routers like fixed-length numeric addresses because they are cheap to process; names are friendly to people but carry no information that helps the network locate a host, so somebody has to translate. DNS is exactly that translator—a hierarchical database distributed around the world—and it is the first step of nearly every web visit and every email delivery.

### 7.1.1 A Hierarchical Namespace

The DNS name space is a tree. In `cicada.cs.princeton.edu`, `edu` is a top-level domain, `princeton.edu` is the domain registered by Princeton University, and `cs.princeton.edu` is a subdomain run by the Department of Computer Science itself; every node of the tree is a domain, and a domain name is the path from that node up to the root.

Administratively, the tree is partitioned into zones: a zone is a subtree delegated to some institution, and where the cuts fall is up to the institution. At each cut, NS records hand authority to the next level, a move called delegation.

- Root name servers hold the NS records for all top-level domains and are where every resolution starts; there are 13 root server identities, expanded by anycast into more than a thousand instances worldwide.
- Top-level domain (TLD) servers are responsible for top-level domains such as `.com`, `.edu`, and `.cn`, answering which name servers are authoritative for a given domain.
- Authoritative name servers give the final answers for an institution's own zone.
- Recursive resolvers, run by ISPs, companies, or public DNS services, are the intermediaries that walk through the whole resolution on a client's behalf.

### 7.1.2 Recursive and Iterative Queries

A host usually runs only a stub resolver: it sends the query to a recursive resolver and asks for a final answer—this is a recursive query. The resolver, in turn, issues iterative queries to the root, the TLD, and the authoritative servers: instead of chasing the answer on the resolver's behalf, each server replies only "ask the next level", attaching the NS records for the next zone together with the A records (glue records) the resolver will need to reach it.

1. The resolver asks a root server for the address of `penguins.cs.princeton.edu`. The root does not know the answer, but replies that `.edu` is handled by these servers.
2. The resolver asks the `.edu` TLD servers (using the glue records) and receives the NS records for `princeton.edu`.
3. It asks the authoritative servers for `princeton.edu` and receives the NS records for `cs.princeton.edu`.
4. It asks the authoritative servers for `cs.princeton.edu` and finally obtains the A record for `penguins.cs.princeton.edu`.

The reason for this division of labor is clear: root and TLD servers are scarce resources shared by the whole world, so answering once and immediately passing the baton keeps their load minimal; recursive resolvers run errands for a fixed population and keep the answers they hear along the way—caching thereby becomes their second job.

### 7.1.3 Caching and TTL

Every DNS reply carries a Time To Live (TTL), which says how long the answer may be cached. The domain's administrator weighs the value: longer TTLs lighten the authoritative servers' load, but an updated record takes effect only as the old caches expire; shorter TTLs make changes immediate, yet query storms then fall directly on the authoritative servers—the 60-second TTL in the textbook's example is a common modern choice. A query for a nonexistent name also returns a negative reply carrying a TTL, and negative caching likewise absorbs a great deal of repeated traffic.

### 7.1.4 Resource Records

Every DNS entry is a resource record, which can be summarized as a 5-tuple: the name (Name), the TTL, the class (Class, almost always IN), the type (Type), and the value (Value); the type says how the value should be interpreted:

| Type | Meaning of the value |
|---|---|
| A | The IPv4 address for the name |
| AAAA | The IPv6 address for the name |
| CNAME | The canonical name that the alias points to |
| NS | The authoritative name servers for the zone |
| MX | The mail exchangers for the domain, with priorities |

The textbook demonstrates a real lookup with `dig`, the most commonly used command-line DNS tool:

```
$ dig www.cs.princeton.edu

;; QUESTION SECTION:
;www.cs.princeton.edu.   IN  A

;; ANSWER SECTION:
www.cs.princeton.edu.     60  IN  CNAME  coreweb.cs.princeton.edu.
coreweb.cs.princeton.edu. 60  IN  A     128.112.136.35
```

The answer is a CNAME chain: `www.cs.princeton.edu` is an alias, so the resolver follows the CNAME to the canonical name `coreweb.cs.princeton.edu` and fetches its A record. Separating the alias from the physical machine pays off when the web server moves: only the CNAME needs updating, and external users follow it to the new machine within at most 60 seconds. The textbook uses this to point out how the network juggles three levels of identifiers: users speak in domain names, DNS translates names into IP addresses at the application layer, and the translation from IP addresses into link-layer addresses (ARP) happens one hop at a time, down in the layer below.

## 7.2 TLS: Turning TCP into an Encrypted Channel

Once the Web became popular, online transactions immediately exposed three needs: protection from eavesdropping, protection from tampering, and assurance that the party on the other end is really the merchant. Transport Layer Security (TLS) was born for exactly these needs. It sits between an application protocol such as HTTP and TCP, and presents the same interface upward as an ordinary transport protocol—the application keeps writing bytes into a stream, and TLS makes sure they arrive with three guarantees:

- Confidentiality: an eavesdropper sees only ciphertext.
- Integrity: any modification of the data is detected.
- Authentication: one end of the connection can confirm the identity of the other (most commonly, the browser authenticating the server).

HTTP running over TLS is HTTPS, which by default uses TCP port 443; HTTP itself is unchanged, merely delivering to TLS what it would otherwise have delivered to TCP. TLS's predecessor is Netscape's SSL, and the two differ only in details; implementations ship inside browsers and operating systems today, so applications and users rarely notice that this layer exists.

### 7.2.1 The Division of Labor: Symmetric and Public-Key Cryptography

The workhorse of modern encryption is the symmetric cipher: both parties hold the same key and use it to encrypt and to decrypt. It is fast enough to apply to every byte, with AES as the representative; the difficulty is that the two parties must first safely obtain the same key—$N$ people communicating pairwise need $N(N-1)/2$ keys, which cannot simply be distributed across the network in the clear. Public-key ciphers invert the problem: keys come in pairs, the public key is published freely and the private key never revealed; whatever the public key encrypts only the private key can decrypt, and a signature made with the private key anyone can verify—at the price of being orders of magnitude slower.

The division of labor in TLS follows naturally: public-key cryptography (or the Diffie–Hellman key exchange) handles authentication and negotiates a one-time symmetric session key, after which all bulk data goes to the symmetric cipher. Take the (EC)DHE exchange that TLS 1.3 requires: the two parties publicly exchange $g^a \bmod p$ and $g^b \bmod p$, and each independently computes the shared secret $g^{ab} \bmod p$; an attacker sees only the two public values and cannot recover the secret in feasible time. Because each handshake uses ephemeral keys, TLS 1.3 has forward secrecy by construction: even if the long-term private key leaks later, past sessions stay sealed. Binding "this public key" to "this identity" is the business of certificates in the next subsection.

### 7.2.2 Certificates, CAs, and Chains of Trust

A bare public key proves nothing: why should you believe that this particular key belongs to `www.youtube.com`? The answer is a certificate: a third party called a Certification Authority (CA), trusted to verify identities before signing, uses its own private key to sign the binding of "identity + public key". Browsers and operating systems ship with a small set of root CAs preinstalled (the trust anchors); during the handshake a server presents a certificate chain of root → intermediate CA → server, and the browser verifies signatures up to a trusted root. This system is the foundation of Web trust, and it has had failures: a CA verifies the requester's identity before issuing, misissued certificates can be revoked, and maximum certificate lifetimes have been squeezed from several years down to under one.

### 7.2.3 The TLS 1.3 Handshake

TLS 1.3 was finalized in 2018 as a thorough housecleaning: key exchanges without forward secrecy (such as the old RSA approach of encrypting the session key with the server's public key), legacy block ciphers, MD5/SHA-1, and compression were all removed, leaving only authenticated encryption (AEAD); establishing a secure connection was also compressed to a single round trip (1-RTT). The message flow is:

```
Client                                                        Server
------                                                        ------
ClientHello
  (key_share: ECDHE public value,
   supported_groups, cipher_suites,
   SNI, ALPN)
-------------------------------------------------------------->
                                       ServerHello  (key_share)
                                       {EncryptedExtensions}
                                       {Certificate}
                                       {CertificateVerify}
                                       {Finished}
<--------------------------------------------------------------
{Finished}
-------------------------------------------------------------->
application data  <-------------------------->  application data

{...} = protected with the handshake traffic keys
```

The client puts its (EC)DHE public value in the ClientHello (the key share) right away, and the server answers with its own public value and a chosen cipher suite in the ServerHello; everything the server sends afterward—including its certificate—is protected with the handshake traffic keys, no longer in the clear. Both sides use HKDF to derive per-direction session keys from the (EC)DHE shared secret and the entire handshake transcript; each side's Finished seals a digest of all the handshake messages under the keys, so any tampering earlier (a downgrade attack, for example) is exposed at that point. Once the handshake completes, the client immediately fires its first request—the whole setup costs one round trip.

After the handshake, transmission is handled by the record protocol: application data is chopped into records, each encrypted and authenticated with AEAD, with different keys for each direction; every record is bound to an implicit sequence number that never appears explicitly, so replay and reordering are detected at once. Older TLS first derived a 384-bit master secret from the pre-master secret, then derived six keys from it (an encryption key, an authentication key, and initialization vectors per direction); 1.3's derivation is simpler, but the principle is the same: spread the entropy from one exchange across keys for each direction and purpose.

Returning clients can be even faster: after a handshake, the server issues a session ticket; on the next connection the client presents it, both sides derive a new session from the previous master secret, and the client may even stuff its first application data (0-RTT data) into the very first flight. The price is that 0-RTT data is not replay-proof and should carry only idempotent requests (a GET, for example). The textbook closes with a larger lesson: TLS originally designed session resumption for a world of one TCP connection per request; HTTP later solved that problem with persistent connections, and resumption was redesigned in TLS 1.3 accordingly—**which layer should solve which problem changes as the network evolves**.

## 7.3 HTTP: The Web's Application-Layer Protocol

HTTP is the request/reply protocol between browsers and web servers; an HTTP/1.1 message is plaintext: a start line (START_LINE) first, then a set of header lines of the form "name: value", and only after a blank line comes the body.

```
GET /index.html HTTP/1.1
Host: www.cs.princeton.edu

HTTP/1.1 200 OK
Content-Type: text/html
Content-Length: 128

<html>...</html>
```

### 7.3.1 Methods, Status Codes, and Headers

A request's start line states three things: the method (what to do to the resource), the URL or path (to which resource), and the protocol version. The common methods are listed below; this set of semantics has been inherited unchanged by every later version:

| Method | Meaning |
|---|---|
| GET | Retrieve the resource identified by the URL |
| HEAD | Retrieve metainformation about the resource, without the body |
| POST | Submit data to the server (forms, uploads, and so on) |
| PUT | Store the resource under the specified URL |
| DELETE | Delete the resource at the specified URL |
| OPTIONS | Ask which operations the server supports |

A response's start line gives the protocol version, a three-digit status code, and a short phrase; status codes fall into five classes by their first digit:

| Class | Meaning | Common examples |
|---|---|---|
| 1xx | Informational | `100 Continue` |
| 2xx | Success | `200 OK` |
| 3xx | Redirection | `301 Moved Permanently`, `302 Found` |
| 4xx | Client error | `404 Not Found` |
| 5xx | Server error | `502 Bad Gateway` |

Headers are key–value pairs shared by both sides: `Host` lets one IP host many websites (virtual hosting); `Content-Type` and `Content-Length` describe the body; the conditional request `If-Modified-Since` lets a cache fetch the body only if the resource has changed, and together with `Expires` and the other cache directives, lets browsers and proxy caches confidently avoid going back to the origin; redirection (302) can also point a request at a nearby cache node—one of the cornerstones on which content distribution networks (CDNs) run.

HTTP/1.0 opened a separate TCP connection for every object: a page with a dozen images meant a dozen connections, each paying connection setup and slow start over again. HTTP/1.1 introduced persistent connections: multiple request/reply exchanges reuse a single TCP connection, eliminating repeated handshakes and letting TCP's congestion window carry over; servers time out idle connections automatically. But requests on a connection are still served strictly in order—a slow response holds up every request behind it, which is exactly where HTTP/2 takes over.

### 7.3.2 Binary Framing and Multiplexing

HTTP/2 was standardized by the IETF in 2015. It changes HTTP's semantics not at all—methods, status codes, URIs, and headers are all preserved—and changes only the wire format: messages are no longer parsed as text lines but chopped into binary frames; each frame belongs to a stream with a unique identifier, and many streams run on one TCP connection with their frames interleaved. A huge response to request A can no longer block request B behind it, and application-layer head-of-line blocking is solved. Companion features include header compression (HPACK) and server push; the latter proved of limited value, and the major browsers have dropped it.

Head-of-line blocking, however, was not eliminated—merely pushed down a layer: all streams share one TCP connection, and when TCP loses any single segment, delivery of subsequent bytes to every stream must wait for its retransmission—one lost packet stalls every stream on the connection. Curing it requires touching the transport layer itself.

### 7.3.3 HTTP/3 and QUIC: Moving Transport Functionality into User Space

QUIC was developed by Google and later standardized by the IETF. It runs over UDP and moves the transport layer's key capabilities into user space: stream multiplexing is native—one stream's loss affects only that stream, while congestion signals are shared connection-wide; the cryptographic handshake is folded into connection establishment, saving a round trip compared to "TCP handshake first, then TLS"; and connections are identified by connection IDs, so a phone moving from Wi-Fi to cellular keeps its connection across the change of IP address. Living in user space also means the protocol ships and iterates with browser and server releases—kernel TCP has been nearly frozen for over a decade, while QUIC evolves weekly. HTTP/3 runs over QUIC and is supported by all major browsers; older servers will coexist for a long time, making version negotiation the norm.

The textbook's verdict cuts to the point: HTTP is a request/reply protocol, while TCP offers an unstructured byte-stream abstraction, and the two are fundamentally mismatched; rather than patching TCP again and again, it is better to grow the transport protocol into the shape the application needs. QUIC is a living lesson in "putting functionality in the layer that needs it", and one more appearance of the layering theme that recurs throughout this course.

## 7.4 Datacenter Networking

A click on a web page usually lands not on "a server" but on one of a hundred thousand machines inside a warehouse-sized datacenter, itself one of dozens of such buildings worldwide. The east-west traffic between machines inside the building—replica synchronization, MapReduce-style distributed computation, gradient exchanges during machine-learning training—routinely exceeds the north-south traffic between the building and the public Internet; the networks that carry it have accordingly grown into something quite different from the public Internet.

### 7.4.1 The Leaf–Spine Topology

The most common shape is the two-tier leaf–spine topology: leaf switches sit at the top of each rack to connect that rack's servers, and every leaf is connected to every spine switch, so any two servers are exactly two hops apart (leaf → spine → leaf), and any two leaves are joined by the same number of equally wide paths. The network's bisection bandwidth no longer rides on one big chassis switch in the core but is built out of redundant paths. The idea descends from the Clos networks of telephone switching, and the whole fabric is assembled from cheap merchant-silicon switches—swap one when it breaks, route around it and move on.

### 7.4.2 Equal-Cost Multi-Path (ECMP)

There are many equal-cost paths between any two leaves—which one to take? The most common answer is Equal-Cost Multi-Path (ECMP): hash each flow's 5-tuple (source and destination IP addresses, source and destination ports, protocol number) and pin the flow to a path by $h = \mathrm{hash}(\text{5-tuple}) \bmod N$. A given flow always takes the same path, which avoids reordering, and distinct flows are spread across the paths. The weakness is that the hash knows nothing about flow size: several long-lived elephant flows that happen to hash onto the same link still congest it, and a sizable research field of flow scheduling has grown around this problem.

### 7.4.3 Incast

Datacenters have a communication pattern rarely seen elsewhere: dozens of machines all sending their results to one aggregator at the same moment, known as Incast. Dozens of flows converge on a single egress port of one switch, its buffer fills almost immediately, and the switch starts dropping packets; TCP's minimum retransmission timeout is measured in milliseconds, so a single loss stalls everything for a millisecond-scale window—for a network whose latencies are measured in microseconds, that is a throughput collapse, the Incast collapse. Mitigations include pacing at the senders, smaller buffer and timeout parameters, and switch congestion notifications; Incast has accordingly become a classic problem of datacenter networking research.

### 7.4.4 RDMA

Distributed training and distributed storage have pushed "remote memory access" to center stage. Remote Direct Memory Access (RDMA) lets the network interface card bypass the kernel and read and write application memory directly: not a single copy happens (zero-copy), and latencies are measured in microseconds. The mainstream incarnation is RoCE over Ethernet, but RDMA is acutely sensitive to packet loss—it lacks TCP's decades of battle-tested backoff, so switches must make the network nearly lossless with tools such as priority flow control (PFC), which in turn raises new problems such as deadlocks. Most gradients exchanged between machines training today's large models ride on such networks.

### 7.4.5 Why the Giants Build Their Own

The textbook gives this past decade's shift a blunt title: "the cloud is eating the Internet". Hyperscale cloud providers operate datacenters at dozens of locations worldwide, run private backbones between them to keep data in sync, and push the hottest content down to the datacenter nearest each user. Why build their own? On scale, commercial switches cannot keep up with the growth of internal traffic; on cost, white-box switches plus in-house software are far cheaper than top-shelf chassis equipment; on control, a self-built network can take whatever topology and protocols best fit the business, coordinated centrally under the software-defined networking (SDN) paradigm. The largest companies' networks now rival any telecom backbone in scale and engineering substance.
