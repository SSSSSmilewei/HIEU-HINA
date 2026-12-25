> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 33. DNSSEC

**DNSSEC** 是常规 DNS 的扩展，为所有发送的 DNS 消息提供完整性和认证性。快速检查：为什么我们不关心 DNSSEC 的机密性？[^1]

## 33.1. 对记录进行签名

我们希望每条 DNS 记录都具有完整性和认证性，并且希望每个人都能验证记录的完整性和认证性。数字签名在这种情况下非常合适，因为只有拥有私钥的人才能创建签名，而每个人都可以使用公钥来验证签名。

为了确保完整性和认证性，让每个名称服务器生成一对公钥/私钥，并用其私钥对它发送的每条记录进行签名。当名称服务器收到 DNS 请求时，它会把记录连同对这些记录的签名和公钥一起发送给解析器。解析器使用公钥来验证这些记录上的签名。

由于有签名，网络攻击者（MITM、在路上攻击者、离路攻击者）无法在不被发现的情况下篡改数据或注入恶意数据（完整性）。此外，解析器可以缓存签名和公钥，并随时检查这些记录确实来自该名称服务器（认证性）。

你可能会发现这个设计中的一个缺陷：如果名称服务器是恶意的怎么办？那么恶意名称服务器可以返回对恶意记录的有效签名。我们如何修改设计来防止这种情况？

## 33.2. 委托信任

到目前为止，我们设计中的主要问题是我们缺少一个 _信任锚_。我们希望 DNSSEC 能防御恶意名称服务器，因此我们不能隐式信任名称服务器。然而，如果我们不信任任何人，那么 DNSSEC 就永远无法工作（我们将永远不会信任得到的任何记录），所以我们必须首先选择一个信任锚，一个我们隐式信任的实体。在 DNSSEC 中，根服务器就是信任锚：每台计算机都自动假定根服务器是诚实且未被攻破的。在现实生活中，这是一个安全的假设，因为监管互联网的组织会举行极其正式的仪式，以确保根服务器未被攻破。（如果你感兴趣，可以在[这里进一步了解根签名仪式](https://www.cloudflare.com/dns/dnssec/root-signing-ceremony/)。）

有了信任锚，我们现在就可以把信任从信任锚 _委托信任_ 给其他人。如果 root 为 Alice 背书，那么你也可以确信 Alice 是可信的，因为你隐式信任 root。同样，如果 Alice 为 Bob 背书，那么你也可以确信 Bob 是可信的，因为你信任 Alice。这种从 root 开始的信任委托，就是 DNSSEC 如何把信任从 root 委托给所有合法名称服务器，同时防御恶意名称服务器的方式。

考虑两方：root 和 Alice，它们各自拥有一个公钥和一个私钥。你信任 root，因为它是信任锚。root 可以通过 _签署 Alice 的公钥_ 来把信任委托给 Alice。root 对 Alice 公钥的签名实际上表示 Alice 的公钥是可信的，并且 root 信任 Alice 使用其对应私钥签名的任何消息。

现在，当 Alice 签署一条消息时，我们可以使用 Alice 的公钥来验证该消息确实由 Alice 正确签名。此外，我们知道 Alice 的公钥是可信的，因为 root 已经签署了它，而我们隐式信任 root。

如果 Alice 是恶意的，那么 root 就不会通过签署她的公钥来把信任委托给她，因为我们信任 root 是诚实且未被攻破的。

我们可以把这种委托思想应用到整个 DNS 树。每个名称服务器都会签署其所有受信任的子名称服务器的公钥。例如，root 签署 `.edu` 的公钥。我们信任 root，而 root 签署了 `.edu` 的公钥，所以现在我们信任 `.edu`。接下来，`.edu` 签署 `berkeley.edu` 的公钥。我们信任 `.edu`，而 `.edu` 签署了 `berkeley.edu` 的公钥，所以现在我们信任 `berkeley.edu`。

## 33.3. DNSSEC 直观理解

记住这些想法，让我们重新审视之前对 `eecs.berkeley.edu` 的 DNS 查询，并将其转换为安全的 DNSSEC 查询。_DNSSEC 新增的内容以斜体表示。_

<img src="https://textbook.cs161.org/assets/images/network/dns/dnsquery.png" alt="Diagram of a recursive DNS query, where your resolver queries the root
nameserver first in query 1 and response 2, then the nameserver at the second level of the tree in query 3 and response 4, then a nameserver at the third level of the tree in query 5 and response 6" />

1. 你向根名称服务器：请告诉我 `eecs.berkeley.edu` 的 IP 地址。

2. 根服务器向你：我不知道，但我可以把你重定向到另一个拥有更多信息的名称服务器。这个名称服务器负责 `.edu` 区域。它的人类可读域名是 `a.edu-servers.net`，IP 地址是 `192.5.6.30`。_这是对下一个名称服务器公钥的签名。如果你信任我，那么现在你也信任它们。最后，这是我的公钥。_

3. 你向 `.edu` 名称服务器：请告诉我 `eecs.berkeley.edu` 的 IP 地址。

4. `.edu` 名称服务器向你：我不知道，但我可以把你重定向到另一个拥有更多信息的名称服务器。这个名称服务器负责 `berkeley.edu` 区域。它的人类可读域名是 `adns1.berkeley.edu`，IP 地址是 `128.32.136.3`。_这是对下一个名称服务器公钥的签名。如果你信任我，那么现在你也信任它们。最后，这是我的公钥。_

5. 你向 `berkeley.edu` 名称服务器：请告诉我 `eecs.berkeley.edu` 的 IP 地址。

6. `berkeley.edu` 名称服务器向你：好的，`eecs.berkeley.edu` 的 IP 地址是 `23.185.0.1`。_最后，这是我的公钥以及对答案的签名。_

注意，我们隐式信任来自根的所有已签名消息，因为根是我们的信任锚。在实践中，所有 DNS 解析器都硬编码了根的公钥，任何用该硬编码密钥验证的消息都会被隐式信任。

恭喜，你现在已经掌握了 DNSSEC 工作原理的全部直觉！本节剩余部分将展示我们如何在 DNS 中实现这一设计。

## 33.4. 新的 DNSSEC 记录类型

为了在 DNS 消息中存储密码学信息，我们需要引入几种新的记录类型。

**`DNSKEY` 类型记录**编码一个公钥。

**`RRSIG` 类型记录**是对消息中一组多个其他记录的签名，这些记录都属于同一类型。例如，如果权威区段返回 13 条 `NS` 类型记录，你可以用一个 `RRSIG` 类型记录一次性对这 13 条记录签名。然而，要对附加区段中的 26 条 `A` 类型记录签名，你需要另一个 `RRSIG` 类型记录。除了实际的密码学签名之外，`RRSIG` 类型记录还包含被签名记录的类型、签名创建和过期日期，以及签名者的身份（关于应使用哪个公钥/`DNSKEY` 记录来验证此签名的信息）。

**`DS`（Delegated Signer）类型记录**是签名者名称与子级公钥的哈希。`DS` 记录与一个对 `DS` 记录进行签名的 `RRSIG` 记录结合后，实际上允许每个名称服务器为其受信任子级的公钥签名。

所有 DNSSEC 密码学记录还额外包含一些（无关紧要的）元数据，例如用于签名/验证/哈希的算法是哪一个。

你可能已经注意到，附加记录的数量总是比响应中实际出现的附加记录数量多 1。例如，考虑我们常规 DNS 查询演练中的最后一个查询：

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

该响应报告有 1 条附加记录，但根本没有显示任何附加记录。这个额外记录对应于 `OPT` 伪区段（就在问题区段上方可见）。该伪区段为 DNSSEC 专用标志提供了额外空间（例如 `DO` 标志请求 DNSSEC 信息），但为了与常规 DNS 向后兼容，该区段在请求和回复中发送时会被编码为一条附加记录。

## 33.5. 密钥签名密钥与区域签名密钥

DNSSEC 中还有最后一个复杂问题——如果名称服务器想要更换其密钥对怎么办？例如，如果攻击者窃取了受信任名称服务器的私钥，那么更换密钥就是必要的，因为此时攻击者可以冒充受信任的名称服务器。

在我们当前的 DNSSEC 设计中，想要更换密钥的名称服务器必须通知其父名称服务器，以便父服务器可以更改 DS 记录（该记录为子级的公钥背书）。事实证明，这个过程很难安全地执行，并且很容易出错。

为了尽量减少这种困难的密钥更换协议的使用，每个 DNSSEC 名称服务器生成两个公钥/私钥对。**密钥签名密钥（KSK）**仅用于签名区域签名密钥，而**区域签名密钥（ZSK）**用于签名其他所有内容。

<img src="https://textbook.cs161.org/assets/images/network/dnssec/zsk.png" alt="Diagram depicting a ZSK used to sign records" width="70%">

在我们之前使用一个密钥对的设计中，名称服务器发送（1）一组记录，（2）对这些记录的签名，以及（3）公钥（由父级背书）。DNS 解析器使用该公钥验证签名，并接受这组记录。

<img src="https://textbook.cs161.org/assets/images/network/dnssec/ksk.png" alt="Diagram depicting a KSK used to sign a ZSK, which is then used to sign records" width="70%">

在我们使用两个密钥对的新设计中，名称服务器发送（1）ZSK 公钥，（2）对 ZSK 公钥的签名，以及（3）KSK 公钥（由父级背书）。DNS 解析器使用 KSK 公钥验证签名，并接受 ZSK 公钥。请注意，这与之前用于签名记录的结构完全相同，但在此情况下，记录是 ZSK 公钥，并使用 KSK 签名。

思考这一步的另一种方式是回想：父级通过签名子级的公钥来背书子级。你可以把 KSK 看作“父级”，把 ZSK 看作“子级”，二者都在同一个名称服务器内。父级（KSK）通过签名 ZSK 公钥来背书子级（ZSK）。

第一步的结果是，我们现在拥有一个受信任的 ZSK 公钥。第二步与之前相同：名称服务器发送一组记录、对这些记录的签名（使用 ZSK 私钥），以及 ZSK 公钥（由上一步中的 KSK 背书）。

<img src="https://textbook.cs161.org/assets/images/network/dnssec/dnssec.png" alt="Diagram of the full chain of trust in DNSSEC. The trust anchor is the root's KSK, which is used to sign the root's ZSK, which is used to sign .edu's KSK, which is used to sign .edu's ZSK, which is used to sign berkeley.edu's KSK, which is used to sign berkeley.edu's ZSK, which is used to sign berkeley.edu's A record" width="70%">

下面是整个双密钥 DNSSEC 的示意图。每种颜色（蓝色、绿色、橙色）代表一个名称服务器。较浅的阴影表示使用 KSK 签名的记录。较深的阴影表示使用 ZSK 签名的记录。

验证过程如下。

- 浅蓝色：由于我们的信任锚，我们信任根的 KSK（1）。根的 KSK 对其 ZSK 进行签名，所以现在我们可以信任根的 ZSK（2-3）。

- 深蓝色：我们信任根的 ZSK。根的 ZSK 对 `.edu` 的 KSK 进行签名（4-5），所以现在我们可以信任 `.edu` 的 KSK。

- 浅绿色：我们信任 `.edu` 的 KSK（6）。`.edu` 的 KSK 对 `.edu` 的 ZSK 进行签名，所以现在我们可以信任 `.edu` 的 ZSK（7-8）。

- 深绿色：我们信任 `.edu` 的 ZSK。`.edu` 的 ZSK 对 `berkeley.edu` 的 KSK 进行签名（9-10），所以现在我们可以信任 `berkeley.edu` 的 KSK。

- 浅橙色：我们信任 `berkeley.edu` 的 KSK（11）。`berkeley.edu` 的 KSK 对 `berkeley.edu` 的 ZSK 进行签名，所以现在我们可以信任 `berkeley.edu` 的 ZSK（12-13）。

- 深橙色：我们信任 `berkeley.edu` 的 ZSK。`berkeley.edu` 的 ZSK 对最终答案记录进行签名（14-15），所以现在我们可以信任最终答案。

## 33.6. DNSSEC 查询演练

现在，我们准备好在实际操作中查看完整的 DNSSEC 查询。和之前一样，你可以在家里使用 [`dig` 工具](<https://en.wikipedia.org/wiki/Dig_(command)>) 试一试——记得设置 `+norecurse` 标志，以便自己展开递归过程，并记得设置 `+dnssec` 标志以启用 DNSSEC。

首先，我们向根服务器查询其公钥。回想一下，根的 IP 地址 `198.41.0.4` 是公开已知且硬编码的。

```shell
$ dig +norecurse +dnssec DNSKEY . @198.41.0.4

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 7149
;; flags: qr aa; QUERY: 1, ANSWER: 3, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1472
;; QUESTION SECTION:
;.             IN    DNSKEY

;; ANSWER SECTION:
.    172800    IN    DNSKEY    256 {ZSK of root}
.    172800    IN    DNSKEY    257 {KSK of root}
.    172800    IN    RRSIG     DNSKEY {signature on DNSKEY records}
...
```

在此响应中，根返回了其公钥 ZSK、公钥 KSK，以及一条覆盖两条 `DNSKEY` 类型记录的 `RRSIG` 类型记录。我们可以使用公钥 KSK 来验证公钥 ZSK 上的签名。

因为我们隐式信任根服务器的 KSK（信任锚），并且根服务器的 KSK 为其 ZSK 签名，所以我们现在信任根服务器的 ZSK。

接下来，我们向根服务器查询 `eecs.berkeley.edu` 的 IP 地址。

```shell
$ dig +norecurse +dnssec eecs.berkeley.edu @198.41.0.4

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 5232
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 15, ADDITIONAL: 27

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 4096
;; QUESTION SECTION:
;eecs.berkeley.edu.           IN   A

;; AUTHORITY SECTION:
edu.                 172800   IN   NS      a.edu-servers.net.
edu.                 172800   IN   NS      b.edu-servers.net.
edu.                 172800   IN   NS      c.edu-servers.net.
...
edu.                 86400    IN   DS      {hash of .edu's KSK}
edu.                 86400    IN   RRSIG   DS {signature on DS record}

;; ADDITIONAL SECTION:
a.edu-servers.net.   172800   IN   A       192.5.6.30
b.edu-servers.net.   172800   IN   A       192.33.14.30
c.edu-servers.net.   172800   IN   A       192.26.92.30
...
```

与常规 DNS 相比，DNSSEC 不会删除任何记录——问题区、回答区（此处为空）、权威区和附加区都包含与常规 DNS 相同的记录。然而，DNSSEC 在 `DS` 记录上添加了一条 `DS` 记录和一条 `RRSIG` 签名记录。这两条记录一起用根服务器的 ZSK 为 `.edu` 名称服务器的 KSK 签名。由于我们信任根服务器的 ZSK（来自上一步），现在我们就信任 `.edu` 名称服务器的 KSK。

接下来，我们向 `.edu` 名称服务器查询其公钥。

```shell
$ dig +norecurse +dnssec DNSKEY edu. @192.5.6.30

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 9776
;; flags: qr aa; QUERY: 1, ANSWER: 3, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 4096
;; QUESTION SECTION:
;edu.          IN   DNSKEY

;; ANSWER SECTION:
edu.   86400   IN   DNSKEY  256 {ZSK of .edu}
edu.   86400   IN   DNSKEY  257 {KSK of .edu}
edu.   86400   IN   RRSIG   DNSKEY {signature on DNSKEY records}
...
```

在此响应中，`.edu` 名称服务器返回了其公钥 ZSK、公钥 KSK，以及一条覆盖两条 `DNSKEY` 类型记录的 `RRSIG` 类型记录。我们可以使用公钥 KSK 来验证公钥 ZSK 上的签名。

因为我们信任 `.edu` 名称服务器的 KSK（来自上一步），并且 `.edu` 的 KSK 为其 ZSK 签名，所以我们现在信任 `.edu` 名称服务器的 ZSK。

接下来，我们向 `.edu` 名称服务器查询 `eecs.berkeley.edu` 的 IP 地址。

```shell
$ dig +norecurse +dnssec eecs.berkeley.edu @192.5.6.30

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 60799
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 5, ADDITIONAL: 5

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 4096
;; QUESTION SECTION:
;eecs.berkeley.edu.          IN  A

;; AUTHORITY SECTION:
berkeley.edu.        172800  IN  NS     adns1.berkeley.edu.
berkeley.edu.        172800  IN  NS     adns2.berkeley.edu.
berkeley.edu.        172800  IN  NS     adns3.berkeley.edu.
berkeley.edu.        86400   IN  DS     {hash of berkeley.edu's KSK}
berkeley.edu.        86400   IN  RRSIG  DS {signature on DS record}

;; ADDITIONAL SECTION:
adns1.berkeley.edu.  172800  IN  A      128.32.136.3
adns2.berkeley.edu.  172800  IN  A      128.32.136.14
adns3.berkeley.edu.  172800  IN  A      192.107.102.142
...
```

在这个响应中，`.edu` 名称服务器返回 `NS` 和 `A` 类型的记录，这些记录告诉我们接下来要查询哪个名称服务器，就像在常规 DNS 中一样。

此外，响应中有一条 `DS` 类型的记录，以及一个对 `DS` 记录的 `RRSIG` 签名。合理性检查：哪个密钥用于对 `DS` 记录进行签名？[^2] 这两个记录共同对 `berkeley.edu` 名称服务器的 KSK 进行签名。因为我们信任 `.edu` 名称服务器的 ZSK（来自上一步），并且 `.edu` ZSK 签名了 `berkeley.edu` KSK，所以我们现在信任 `berkeley.edu` 名称服务器的 KSK。

接下来，我们向 `berkeley.edu` 名称服务器查询其公钥。

```shell
$ dig +norecurse +dnssec DNSKEY berkeley.edu @128.32.136.3

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 4169
;; flags: qr aa; QUERY: 1, ANSWER: 5, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1220
;; QUESTION SECTION:
;berkeley.edu.         IN  DNSKEY

;; ANSWER SECTION:
berkeley.edu.  172800  IN  DNSKEY  256 {ZSK of berkeley.edu}
berkeley.edu.  172800  IN  DNSKEY  257 {KSK of berkeley.edu}
berkeley.edu.  172800  IN  RRSIG   DNSKEY {signature on DNSKEY records}
...
```

在这个响应中，`berkeley.edu` 名称服务器返回了其公钥 ZSK、公钥 KSK，以及一条覆盖两个 `DNSKEY` 类型记录的 `RRSIG` 类型记录。我们可以使用公钥 KSK 来验证对公钥 ZSK 的签名。

因为我们信任 `berkeley.edu` 名称服务器的 KSK（来自上一步），并且 `berkeley.edu` KSK 签名了其 ZSK，所以我们现在信任 `berkeley.edu` 名称服务器的 ZSK。

最后，我们向 `berkeley.edu` 名称服务器查询 `eecs.berkeley.edu` 的 IP 地址。

```shell
$ dig +norecurse +dnssec eecs.berkeley.edu @128.32.136.3

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 21205
;; flags: qr aa; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1220
;; QUESTION SECTION:
;eecs.berkeley.edu.         IN  A

;; ANSWER SECTION:
eecs.berkeley.edu.  86400   IN  A      23.185.0.1
eecs.berkeley.edu.  86400   IN  RRSIG  A {signature on A record}
```

此响应包含最终答案的 `A` 类型记录，以及对该最终答案的签名。因为我们信任 `berkeley.edu` 名称服务器的 ZSK（来自上一部分），所以我们也信任该最终答案。

## 33.7. 不存在的域名

请记住，DNS 的设计目标是快速且轻量。然而，公钥密码学很慢，因为它需要数学运算。因此，支持 DNSSEC 的名称服务器会 _离线_ 签署记录——记录会提前签署，签名与记录一起保存在服务器中。当服务器收到 DNS 查询时，它可以立即返回已保存的签名，而无需计算它。

离线签名对现有域名很有效，但如果我们收到对不存在域名的请求呢？不存在的域名有无限多个，因此我们无法离线签署所有这类域名。然而，我们也不能 _在线_ 签署对不存在域名的请求，因为这太慢了。此外，在线密码学使名称服务器容易受到一种攻击。合理性检查：这种攻击是什么？[^3]

DNSSEC 对这个问题有一个巧妙的解决方案——名称服务器不是对单个不存在的域名进行签名，而是预先计算对不存在域名 _范围_ 的签名。假设我们有一个包含三个子域名的网站：

```shell
b.example.com
l.example.com
q.example.com
```

如果我们按字母顺序对所有可能的子域名排序，那么存在三段不存在的域名范围：`b` 与 `l` 之间的所有内容、`l` 与 `q` 之间的所有内容，以及 `q` 与 `b` 之间的所有内容（从 z 回绕到 a）。

现在，如果有人查询 `c.example.com`，名称服务器不会签署一条证明该特定域名不存在的消息，而是返回一条 **NSEC 记录**，其中写道：“`b.example.com` 和 `l.example.com` 之间不存在任何域名。已签名，名称服务器。”

NSEC 记录有一个轻微漏洞——注意，每次我们查询一个不存在的域名时，都能发现两个原本可能不知道的有效域名。通过遍历字母表，攻击者现在可以获知该网站每个子域名的名称：

1. 查询 `c.example.com`。收到 NSEC，称 `b` 和 `l` 之间不存在任何内容。攻击者现在知道 `b` 和 `l` 存在。

2. 查询 `m.example.com`。收到 NSEC，称 `l` 和 `q` 之间不存在任何内容。攻击者现在知道 `q` 存在。

3. 查询 `r.example.com`。收到 NSEC，称 `q` 和 `b` 之间不存在任何内容。攻击者已经见过 `b`，因此知道他们已经成功遍历了整个字母表。

有人认为这其实不算漏洞，因为隐藏像 `admin.example.com` 这样的域名是在依赖隐晦式安全。尽管如此，针对此问题的修复尝试被实现为 **NSEC3**，它只是使用每个域名的哈希值，而不是实际域名。

```shell
372fbe338b9f3bb6f857352bc4c6a49721d6066f (l.example.com)
6898bc7daf3054daae05e8763153ee1506e809d5 (q.example.com)
f96a6ec2fb6efbe43002f4cbf124f90879424d79 (b.example.com)
```

域名的顺序变了，但过程相同——如果有人查询 `c.example.com`，其哈希值为 `8dca64e4b6e1724f0d84c5c25c9354d5529ab0a2`，那么 NSEC3 记录会写道：“不存在哈希值介于 `6898b...` 和 `f96a6...` 之间的域名。已签名，名称服务器。”

当然，攻击者仍然可以购买 GPU 并预先计算哈希值来获知域名……于是 [NSEC5](https://datatracker.ietf.org/doc/draft-vcelak-nsec5/) 诞生了。幸运的是，它仍然不在本课程范围内。

## 历年考题

我们在此整理了一份涵盖 DNSSEC 的历年考题列表。

- [2024 年春季期末第 8 题：Check Please](https://assets.cs161.org/exams/sp24/sp24final.pdf#page=17)

[^1]: A：DNS 响应不包含敏感数据。任何人都可以向名称服务器查询相同的信息。
[^2]: A：`.edu` 名称服务器的 ZSK。
[^3]: A：拒绝服务（DoS）。用对不存在域名的请求淹没名称服务器，它就会被迫对所有这些请求进行签名。
