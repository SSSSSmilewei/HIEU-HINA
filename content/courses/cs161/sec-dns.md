> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 32. DNS

互联网通常以两种不同的方式进行索引。人类使用诸如 `google.com` 和 `eecs.berkeley.edu` 这样的可读名称来指代网站，而计算机使用诸如 `172.217.4.174` 和 `23.195.69.108` 这样的 IP 地址来指代网站。**DNS**，即**域名系统**（Domain Name System），是在两者之间进行转换的协议。

## 32.1. 名称服务器

如果有一台服务器存储从每个域名到每个 IP 地址的映射，并且每个人都可以查询它，那将会很好；但不幸的是，没有哪台服务器大到足以存储互联网上每个域名的 IP 地址，同时又快到足以处理全世界产生的 DNS 请求量。相反，DNS 使用许多**名称服务器**组成的集合，这些服务器专门用于回复 DNS 请求。

每个名称服务器负责一个特定的域名区域，因此没有哪台单一服务器需要存储互联网上的每个域名。例如，负责 `.com` 区域的名称服务器只需要回答以 `.com` 结尾的域名的查询。该名称服务器不需要存储任何与 `wikipedia.org` 相关的 DNS 信息。同样，负责 `berkeley.edu` 区域的名称服务器不需要存储任何与 `stanford.edu` 相关的 DNS 信息。

尽管名称服务器有特殊用途（响应 DNS 请求），但它就像你可以在互联网上联系到的任何其他服务器一样——每个名称服务器都有一个人类可读的域名（例如 `a.edu-servers.net`）和一个计算机可读的 IP 地址（例如 `192.5.6.30`）。注意不要将域名与区域混淆。例如，这个名称服务器的域名中包含 `.net`，但它响应针对 `.edu` 域名的 DNS 请求。

## 32.2. 名称服务器层次结构

你可能会注意到这种设计存在两个问题。首先，`.com` 区域可能比整个互联网小，但让一台名称服务器存储所有以 `.com` 结尾的域名仍然不切实际。其次，如果存在许多名称服务器，你的计算机如何知道该联系哪一个？

DNS 通过引入一个新思路解决了这两个问题：当你查询一个名称服务器时，名称服务器不再总是返回你所查询域名的 IP 地址，而是还可以将你引导到另一个名称服务器以获取答案。这使得拥有大型区域的名称服务器（例如 `.edu`）可以将你的查询重定向到拥有较小区域的其他名称服务器（例如 `berkeley.edu`）。现在，`.edu` 区域的名称服务器不需要存储任何关于 `eecs.berkeley.edu`、`math.berkeley.edu` 等的信息。相反，`.edu` 名称服务器存储关于 `berkeley.edu` 名称服务器的信息，并将对 `eecs.berkeley.edu`、`math.berkeley.edu` 等的请求重定向到 `berkeley.edu` 名称服务器。

DNS 根据区域将所有名称服务器组织成树状层次结构：

<img src="https://textbook.cs161.org/assets/images/network/dns/dnstree.png" alt="Diagram of an example DNS tree, with the root at the root, the top-level domains .edu, .org, and .com as the second level, and second-level domains such as berkeley.edu, cs161.org, and google.com at the third level" width="75%">

树顶层的**根服务器**拥有其区域内的所有域名（该区域通常写作 `.`）。树中较低层级的名称服务器拥有更小、更具体的区域。每个名称服务器只负责存储关于其子节点的信息，但树底部的名称服务器除外，它们负责存储域名到 IP 地址的实际映射。

DNS 查询总是从根开始。根会将你的查询引导到它的一个子名称服务器。然后你向该子名称服务器发起查询，该名称服务器又会将你重定向到它的一个子节点。此过程重复进行，直到你向树底部的名称服务器发起查询，该服务器将返回与你域名对应的 IP 地址。

为了将你重定向到子名称服务器，父名称服务器必须提供子节点的区域、人类可读的域名和 IP 地址，以便你可以联系该子名称服务器获取更多信息。

例如，对 `eecs.berkeley.edu` 的 DNS 查询可能包含以下步骤。（该查询的漫画版本可在 <https://howdns.works/> 获取。）

<img src="https://textbook.cs161.org/assets/images/network/dns/dnsquery.png" alt="Diagram of a recursive DNS query, where your resolver queries the root
nameserver first in query 1 and response 2, then the nameserver at the second level of the tree in query 3 and response 4, then a nameserver at the third level of the tree in query 5 and response 6" />

1. 你向根名称服务器：请告诉我 `eecs.berkeley.edu` 的 IP 地址。

2. 根服务器向你：我不知道，但我可以把你重定向到另一个拥有更多信息的名称服务器。这个名称服务器负责 `.edu` 区域。它的人类可读域名是 `a.edu-servers.net`，IP 地址是 `192.5.6.30`。

3. 你向 `.edu` 名称服务器：请告诉我 `eecs.berkeley.edu` 的 IP 地址。

4. `.edu` 名称服务器向你：我不知道，但我可以把你重定向到另一个拥有更多信息的名称服务器。这个名称服务器负责 `berkeley.edu` 区域。它的人类可读域名是 `adns1.berkeley.edu`，IP 地址是 `128.32.136.3`。

5. 你向 `berkeley.edu` 名称服务器：请告诉我 `eecs.berkeley.edu` 的 IP 地址。

6. `berkeley.edu` 名称服务器向你：好的，`eecs.berkeley.edu` 的 IP 地址是 `23.185.0.1`。

关于本示例中实际由谁发送 DNS 查询的说明：你的计算机可以手动执行 DNS 查找，但在实践中，你的本地计算机通常会将 DNS 查找任务委托给由你的互联网服务提供商（ISP）提供的 **DNS 递归解析器**，由它发送查询、处理响应，并维护内部记录缓存。执行查找时，你计算机上的 **DNS 存根解析器** 会向递归解析器发送查询，让它完成所有工作，并接收响应。在考虑 DNS 请求时，你通常可以关注递归解析器与名称服务器之间发送的消息。

恭喜，你现在已经理解 DNS 如何将域名转换为 IP 地址！本节其余部分将介绍 DNS 的具体实现细节。

## 32.3 DNS 消息格式

由于每次网站查找都必须从 DNS 查询开始，DNS 被设计得非常轻量且快速——它使用 UDP（尽力而为的数据包，没有 TCP 握手），并且具有相当简单的消息格式。

<img src="https://textbook.cs161.org/assets/images/network/dns/dns_packet.png" alt="DNS packet" width="60%">

第一个字段是 16 位 **标识字段**，每次查询都会随机选择，用于将请求与响应匹配。发送 DNS 查询时，ID 字段会填入随机比特。由于 UDP 是无状态的，DNS 响应必须在 ID 字段中返回相同的比特，以便原始查询发送方知道该响应对应哪个 DNS 查询。

合理性检查：哪些类型的攻击者可以读取这个 ID 字段？哪些类型的攻击者无法读取 ID 字段，并且在攻击 DNS 时必须猜测它？[^1]

接下来的 16 位保留给标志位，用于指明该消息是查询还是响应，以及查询是否成功（例如，如果查询成功，则回复中会设置 `NOERROR` 标志；如果查询询问的是不存在的名称，则回复中会设置 `NXDOMAIN` 标志）。

下一个字段指定所询问的问题数量（实践中始终为 1）。其后的三个字段用于响应消息，并指定消息中包含的 **资源记录**（RR）数量。我们稍后将深入描述这些 RR 类别中的每一类。

消息的其余部分包含 DNS 查询/响应的实际内容。该内容始终组织为一组 RR，其中每个 RR 都是一个带有相关类型的键值对。

为完整起见，DNS 记录键被形式化定义为三元组 `<Name, Class, Type>`，其中 `Name` 是实际的键数据，对于 Internet，`Class` 始终为 `IN`（用于获取 DNS 自身信息的特殊查询除外），而 `Type` 指定记录类型。DNS 记录值包含 `<TTL, Value>`，其中 `TTL` 是生存时间（该记录可被缓存多长时间，以秒为单位），而 `Value` 是实际的值数据。

DNS 中有两种主要类型的记录。**A 类型记录**将域名映射到 IP 地址。键是域名，值是 IP 地址。**NS 类型记录**将区域映射到域名。键是区域，值是域名。

本节的重要要点：每个 DNS 数据包都有一个 16 位随机 ID 字段、一些元数据和一组资源记录。每条记录属于四类之一（问题、答案、权威、附加），并且每条记录包含类型、键和值。存在 A 类型记录和 NS 类型记录。

## 32.4. DNS 查询

现在，让我们完整走一遍针对 `eecs.berkeley.edu` 的 IP 地址的真实 DNS 查询。你可以在家使用 [`dig` 工具](<https://en.wikipedia.org/wiki/Dig_(command)>) 尝试——记得设置 `+norecurse` 标志，这样你就可以自己解开递归过程。

每个 DNS 查询都从根服务器开始。为了实现冗余，实际上全球共有 13 台根服务器。我们可以查询根服务器的 [IP 地址](https://www.iana.org/domains/root/servers)，这些地址是公开且众所周知的。在真实的递归解析器中，这些地址通常是硬编码的。

第一台根服务器的域名是 `a.root-servers.net`，IP 地址是 `198.41.0.4`。我们可以使用 `dig` 向该地址发送 DNS 请求，询问 `eecs.berkeley.edu` 的 IP 地址。

```shell
$ dig +norecurse eecs.berkeley.edu @198.41.0.4

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 26114
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 13, ADDITIONAL: 27

;; QUESTION SECTION:
;eecs.berkeley.edu.          IN   A

;; AUTHORITY SECTION:
edu.                172800   IN   NS   a.edu-servers.net.
edu.                172800   IN   NS   b.edu-servers.net.
edu.                172800   IN   NS   c.edu-servers.net.
...

;; ADDITIONAL SECTION:
a.edu-servers.net.  172800   IN   A    192.5.6.30
b.edu-servers.net.  172800   IN   A    192.33.14.30
c.edu-servers.net.  172800   IN   A    192.26.92.30
...
```

在答案的第一部分中，我们可以看到头部信息，包括 ID 字段（`26114`）、返回标志（`NOERROR`）以及每个部分返回的记录数。

**问题部分**包含 1 条记录（你可以通过查看头部中的 `QUERY: 1` 来验证）。它的键是 `eecs.berkeley.edu`，类型是 `A`，值为空。这表示我们查询的域名（值为空是因为我们不知道对应的 IP 地址）。

**答案部分**为空（头部中的 `ANSWER: 0`），因为根服务器没有为我们的查询提供直接答案。

**权威部分**包含 13 条记录。第一条记录的键是 `.edu`，类型是 `NS`，值是 `a.edu-servers.net`。这是根服务器在告诉我们区域以及我们应该联系的下一个名称服务器的域名。此部分中的每条记录都对应一个我们接下来可以询问的潜在名称服务器。

**附加部分**包含 27 条记录。第一条记录的键是 `a.edu-servers.net`，类型是 `A`，值是 `192.5.6.30`。这是根服务器通过将权威部分中的某个域名映射到 IP 地址，来告诉我们下一个名称服务器的 IP 地址。

权威部分和附加部分合在一起，给出了下一个名称服务器的区域、域名和 IP 地址。这些信息分散在两个部分中，是为了保持 DNS 消息的键值结构。

为完整起见：`172800` 是每条记录的 TTL（time-to-live，生存时间），此处设为 172,800 秒 = 48 小时。`IN` 是 Internet 类，基本可以忽略。有时你会看到类型为 `AAAA` 的记录，它们对应 [IPv6](https://en.wikipedia.org/wiki/IPv6) 地址（通常的 `A` 类型记录对应 [IPv4](https://en.wikipedia.org/wiki/IPv4) 地址）。

合理性检查：我们接下来查询哪个名称服务器？我们如何知道该名称服务器位于何处？我们向该名称服务器查询什么？[^2]

```shell
$$ dig +norecurse eecs.berkeley.edu @192.5.6.30

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 36257
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 3, ADDITIONAL: 5

;; QUESTION SECTION:
;eecs.berkeley.edu.           IN   A

;; AUTHORITY SECTION:
berkeley.edu.        172800   IN   NS   adns1.berkeley.edu.
berkeley.edu.        172800   IN   NS   adns2.berkeley.edu.
berkeley.edu.        172800   IN   NS   adns3.berkeley.edu.

;; ADDITIONAL SECTION:
adns1.berkeley.edu.  172800   IN   A    128.32.136.3
adns2.berkeley.edu.  172800   IN   A    128.32.136.14
adns3.berkeley.edu.  172800   IN   A    192.107.102.142
...
```

下一次查询同样有一个空的回答部分，权威部分中有 `NS` 条记录，附加部分中有 `A` 条记录，这些记录给出了负责 `berkeley.edu` 区域的名称服务器的域名和 IP 地址。

```shell
$ dig +norecurse eecs.berkeley.edu @128.32.136.3

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 52788
;; flags: qr aa; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1

;; QUESTION SECTION:
;eecs.berkeley.edu.         IN   A

;; ANSWER SECTION:
eecs.berkeley.edu.  86400   IN   A   23.185.0.1
```

最后，最后一次查询以回答部分中单条 `A` 类型记录的形式，给出了与 `eecs.berkeley.edu` 对应的 IP 地址。

在实践中，由于递归解析器会尽可能多地缓存答案，大多数查询可以跳过前几步，并使用缓存的记录，而不是每次都询问根服务器和像 `.edu` 这样的高级别名称服务器。缓存有助于加速 DNS，因为将域名转换为 IP 地址时需要在网络上发送的数据包更少。缓存还有助于减轻最高级别名称服务器上的请求负载。

## 32.5. DNS 安全：Bailiwick

DNS 在面对恶意名称服务器时是不安全的。例如，如果某个 `berkeley.edu` 名称服务器被攻击者接管，它就可以发送指向恶意 IP 地址的应答记录。

然而，更危险的漏洞利用是利用附加区段向缓存中投毒，注入更多恶意 IP 地址。例如，这个恶意 DNS 响应会使解析器将 `google.com` 与攻击者拥有的 IP 地址 `6.6.6.6` 关联起来。

```shell
$ dig +norecurse eecs.berkeley.edu @192.5.6.30

...
;; ADDITIONAL SECTION:
adns1.berkeley.edu.  172800   IN   A    128.32.136.3
www.google.com       999999   IN   A    6.6.6.6
...
```

为了防止任何恶意名称服务器造成过大破坏，解析器实现了 **Bailiwick 检查**。通过 Bailiwick 检查，名称服务器只被允许提供其区域内的记录。这意味着 `berkeley.edu` 名称服务器只能为 `berkeley.edu` 下的域提供记录（不能为 `stanford.edu` 提供记录），`.edu` 名称服务器只能为 `.edu` 下的域提供记录（不能为 `google.com` 提供记录），而根名称服务器可以为任何内容提供记录。

## 32.6. DNS 安全：在路上攻击者与离路攻击者

面对在路上攻击者，DNS 完全不安全——所有内容都以明文发送，因此攻击者可以读取请求，构造带有恶意记录和正确 ID 字段的恶意响应消息，并抢在合法响应之前发送恶意回复。如果恶意记录的生存时间（TTL）被设置为非常大的数值，那么受害者会在很长时间内缓存这些恶意记录。

对于在路上攻击者和离路攻击者而言，如果合法响应先于伪造响应到达，它就会被缓存。缓存将攻击者限制为每周只能尝试少数几次，因为之后对该域的请求可以引用缓存，因此不会发送 DNS 查询。由于离路攻击者必须以 $$1/2^{16}$$ 的成功概率猜中 ID 字段，而且他们每周只能尝试少数几次，人们曾认为 DNS 对离路攻击者是安全的，直到 Dan Kaminsky 在 2008 年发现了 DNS 协议中的一个缺陷。这次攻击如此严重，以至于 Kaminsky 获得了一篇 [Wikipedia 条目](https://en.wikipedia.org/wiki/Dan_Kaminsky)。

## 32.7. DNS 安全：Kaminsky 攻击

Kaminsky 攻击依赖于查询不存在的域名。请记住，对于不存在的域名，合法响应是一个 `NXDOMAIN` 状态且没有其他记录，这意味着不会缓存任何内容！这使得攻击者可以反复进行竞争，直到获胜，而无需等待缓存记录过期。

攻击者现在可以在针对不存在的 `fake161.berkeley.edu` 的伪造响应中包含恶意的附加记录：

```shell
$$ dig fake161.berkeley.edu

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 29439
;; flags: qr aa; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1

;; QUESTION SECTION:
;fake161.berkeley.edu.        IN  A

;; ADDITIONAL SECTION:
berkeley.edu.     999999    IN  A   6.6.6.6
```

如果伪造响应先到达，解析器将缓存恶意的附加记录。请注意，这并不违反 bailiwick 检查，因为负责应答 `fake161.berkeley.edu` 的名称服务器可以为 `berkeley.edu` 提供记录。

既然攻击者可以随心所欲地尝试任意多次，剩下的就是迫使受害者对不存在的域名发起数千次 DNS 查询。这可以通过诱骗受害者访问一个试图加载大量不存在域名的网站来实现：

```shell
<img src="http://fake001.berkeley.edu/image.jpg"/>
<img src="http://fake002.berkeley.edu/image.jpg"/>
<img src="http://fake003.berkeley.edu/image.jpg"/>
...
```

这个 HTML 片段将导致受害者的浏览器尝试从 `http://fake001.berkeley.edu/image.jpg`、`http://fake002.berkeley.edu/image.jpg` 等获取图像。为了获取这些图像，浏览器将首先对域名 `fake001.berkeley.edu`、`fake002.berkeley.edu` 等发起 DNS 请求。对于每个请求，如果合法响应先于恶意响应到达，或者如果离路攻击者猜错 ID 字段，则不会缓存任何内容，因此当受害者对下一个不存在的域名发起下一次 DNS 请求时，攻击者可以立即再次尝试。

Kaminsky 攻击允许在路上攻击者竞速，直到其伪造响应先到达；也允许离路攻击者竞速，直到成功猜中 ID 字段。在常规 DNS 中无法完全消除 Kaminsky 攻击，不过现代 DNS 协议加入了 **UDP 源端口随机化**，使其难度大大提高。

回想一下，UDP 是像 TCP 一样的传输层协议，因此一个 UDP 数据包需要源端口和目的端口。目的端口必须是知名且固定的（实践中始终是 53），这样每个人都能向名称服务器上的正确端口发送 UDP 数据包。然而，DNS 并未规定解析器使用哪个源端口来发送查询，因此源端口随机化为每个查询使用一个随机的 16-bit 源端口。名称服务器必须将响应数据包发回解析器的正确源端口，因此它必须把源端口号包含在响应的目的端口字段中。现在，攻击者必须猜中 16-bit ID 字段和 16-bit 源端口，才能成功伪造响应数据包。这将离路攻击者的成功概率降低到 $$1/2^{32}$$，难度大大提高，但当然并非不可能。

<img src="https://textbook.cs161.org/assets/images/network/dns/source-port-randomization.png" alt="Diagram of source port randomization in use. The query's source port is randomized, and the destination port is 53. The response's source port is 53, and the destination port is the same randomized value" width="60%">

合理性检查：源端口随机化能为抵御在路上攻击者提供多少额外安全性？[^3]

## 往年考题

这里我们整理了一份涵盖 DNS 的往年考题列表。

- [2024 年春季期末第 8 题：请检查](https://assets.cs161.org/exams/sp24/sp24final.pdf#page=17)
- [2023 年秋季期末第 9 题：复核你的工作](https://assets.cs161.org/exams/fa23/fa23final.pdf#page=18)
- [2023 年夏季期末第 10 题：DNS 攻击发现](https://assets.cs161.org/exams/su23/su23final.pdf#page=18)
- [2023 年春季期末第 10 题：不需要安全](https://assets.cs161.org/exams/sp23/sp23final.pdf#page=18)

[^1]：A：MITM 和在路上攻击者可以读取 ID 字段。离路攻击者必须猜测 ID 字段。
[^2]：查询 `a.edu-servers.net`，由于附加段中的记录，我们知道其位置。像之前一样查询 `eecs.berkeley.edu` 的 IP 地址。
[^3]：A：没有，在路上攻击者可以看到源端口值。
