"""UCB CS161 计算机安全（cs161）课程包构建脚本。

数据来源（官方开源）：
- 官方教材 textbook.cs161.org（© David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0），
  源仓库 github.com/cs161-staff/textbook（Jekyll，各章 .md 即原文）。英文原文（仅剥掉
  Jekyll front matter、把 {{ site.baseurl }} 图片地址改写为官方站绝对地址）写入 <id>.en.md，
  中文 .md 由 translate.py（EN→ZH 机器翻译管线）生成，本脚本绝不覆盖 .md。
- 视频双源：B 站中英字幕全集（BV1YGbceREDs，Fall 2023，27 讲逐讲分 P）+ 官方 YouTube
  录像（fa26 课表 lectures.json，按教材章节链接连接）。
- 练手题改编自教材的 Sanity check（答案取自官方脚注），origin: official。

用法（仓库根目录）：
    python3 scripts/courses/cs161/build.py            # 全量重建（不动 .md / 不动 .en.md 已有部分之外）
    python3 scripts/courses/cs161/build.py --check    # 只对账不写文件

缓存：教材源仓库与 fa26 课表在 .staging/course-cache/cs161/（fetch.py 可重跑刷新）。
"""

import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs161")
CACHE = os.path.join(ROOT, ".staging/course-cache/cs161")
SRC = os.path.join(CACHE, "textbook-src")
TB_URL = "https://textbook.cs161.org"

EN_DISCLAIMER = (
    "> This page is the original English text of the UC Berkeley CS 161 textbook *Computer Security* "
    "(textbook.cs161.org; David Wagner, Nicholas Weaver, Peyrin Kao, Fuzail Shakir, Andrew Law, Nicholas Ngai; "
    "CC BY-SA 4.0), assembled by our generation script from the official source repository "
    "(github.com/cs161-staff/textbook) without rewriting. The Chinese translation shown alongside is "
    "machine-assisted by the HINA Association and spot-checked; it is unofficial—for any discrepancy the "
    "English original is authoritative. Both are provided for internal, non-commercial study within our "
    "school only and must not be redistributed.\n"
)

ZH_DISCLAIMER = (
    "> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 "
    "UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、"
    "Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；"
    "中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。"
    "本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。\n"
)

# ---------------------------------------------------------------- 页面清单
# (item_id, zh_title, source 相对 textbook-src 的路径, B 站分 P 号或 None)
# B 站源：BV1YGbceREDs（Fall 2023 全 27 讲，中英字幕）。

BILI = "https://www.bilibili.com/video/BV1YGbceREDs/?p="

MODULES = [
    ("start", "开始之前", []),
    ("principles", "第一单元：安全原则", [
        ("sec-principles", "安全原则", "principles/principles.md", 1),
    ]),
    ("memory", "第二单元：内存安全", [
        ("sec-x86", "x86 汇编与调用栈", "memory-safety/x86.md", 2),
        ("sec-vulns", "内存安全漏洞", "memory-safety/vulnerabilities.md", 3),
        ("sec-mitigations", "内存安全漏洞的缓解措施", "memory-safety/mitigations.md", 5),
    ]),
    ("crypto", "第三单元：现代密码学", [
        ("sec-crypto-intro", "密码学概述", "crypto/intro.md", 6),
        ("sec-symmetric", "对称加密", "crypto/symmetric.md", 7),
        ("sec-hashes", "密码学哈希", "crypto/hashes.md", 9),
        ("sec-macs", "消息认证码", "crypto/macs.md", 9),
        ("sec-prng", "伪随机数生成器", "crypto/prng.md", 10),
        ("sec-keyexchange", "Diffie-Hellman 密钥交换", "crypto/key-exchange.md", 10),
        ("sec-pubkey", "公钥加密", "crypto/public-key.md", 11),
        ("sec-signatures", "数字签名", "crypto/signatures.md", 11),
        ("sec-certificates", "证书与公钥基础设施", "crypto/certificates.md", 12),
        ("sec-passwords", "口令安全", "crypto/passwords.md", 12),
        ("sec-casestudies", "案例研究", "crypto/case-studies.md", 12),
        ("sec-bitcoin", "比特币：去中心化", "crypto/bitcoin.md", 27, True),
    ]),
    ("web", "第四单元：Web 安全", [
        ("sec-web-intro", "Web 安全概述", "web/intro.md", 13),
        ("sec-sqli", "SQL 注入", "web/sqli.md", 16),
        ("sec-xss", "跨站脚本攻击（XSS）", "web/xss.md", 15),
        ("sec-csrf", "跨站请求伪造（CSRF）", "web/csrf.md", 14),
        ("sec-cookies", "Cookie 与会话", "web/cookies.md", 14),
        ("sec-sop", "同源策略", "web/sop.md", 13),
        ("sec-captchas", "验证码", "web/captchas.md", 16),
        ("sec-ui-attacks", "用户界面攻击", "web/ui-attacks.md", 15),
    ]),
    ("network", "第五单元：网络安全", [
        ("sec-net-intro", "网络与威胁模型概述", "network/intro.md", 17),
        ("sec-transport", "传输层：TCP 与 UDP", "network/transport.md", 19),
        ("sec-arp", "ARP 欺骗", "network/arp.md", 18),
        ("sec-dhcp", "DHCP 与 NAT", "network/dhcp.md", 18),
        ("sec-dns", "域名系统（DNS）", "network/dns.md", 21),
        ("sec-dnssec", "DNSSEC", "network/dnssec.md", 22),
        ("sec-bgp", "BGP 与路由安全", "network/bgp.md", None),
        ("sec-tls", "传输层安全（TLS）", "network/tls.md", 20),
        ("sec-firewalls", "防火墙", "network/firewalls.md", 23),
        ("sec-ids", "入侵检测系统", "network/intrusion-detection.md", 24),
        ("sec-ids-abusing", "逃避与滥用入侵检测", "network/abusing-intrusion-detection.md", 24, True),
        ("sec-dos", "拒绝服务攻击（DoS）", "network/dos.md", 23),
        ("sec-malware", "恶意软件", "network/malware.md", 25),
        ("sec-tor", "Tor 与匿名性", "network/tor.md", 26, True),
        ("sec-wpa", "WPA 与无线安全", "network/wpa.md", 18, True),
    ]),
    ("appendix", "附录", []),
    ("final", "结课考核", []),
]

PERIODS = {
    "sec-principles": 3,
    "sec-x86": 3, "sec-vulns": 5, "sec-mitigations": 4,
    "sec-crypto-intro": 2, "sec-symmetric": 5, "sec-hashes": 3, "sec-macs": 3, "sec-prng": 3,
    "sec-keyexchange": 3, "sec-pubkey": 4, "sec-signatures": 3, "sec-certificates": 4,
    "sec-passwords": 3, "sec-casestudies": 2, "sec-bitcoin": 2,
    "sec-web-intro": 2, "sec-sqli": 3, "sec-xss": 3, "sec-csrf": 3, "sec-cookies": 2,
    "sec-sop": 1, "sec-captchas": 1, "sec-ui-attacks": 1,
    "sec-net-intro": 2, "sec-transport": 3, "sec-arp": 2, "sec-dhcp": 2, "sec-dns": 3,
    "sec-dnssec": 3, "sec-bgp": 2, "sec-tls": 3, "sec-firewalls": 3, "sec-ids": 2,
    "sec-ids-abusing": 1, "sec-dos": 2, "sec-malware": 2, "sec-tor": 1, "sec-wpa": 1,
    "sec-glossary": 1,
}

GLOSSARY = ("sec-glossary", "术语表", "glossary.md", None, True)


# ---------------------------------------------------------------- 正文改写

FM_RE = re.compile(r"\A---\n[\s\S]*?\n---\n")
LIQUID_RE = re.compile(r"\{\{\s*site\.baseurl\s*\}\}")
COMMENT_RE = re.compile(r"<!--[\s\S]*?-->\n?")
LIQUID_COMMENT_RE = re.compile(r"\{%\s*comment\s*%\}[\s\S]*?\{%\s*endcomment\s*%\}\n?", re.I)
LIQUID_TAG_RE = re.compile(r"\{%[^%]*?%\}\n?")


def strip_liquid(md):
    md = LIQUID_COMMENT_RE.sub("", md)
    md = LIQUID_TAG_RE.sub("", md)
    return md


def page_body(src_path):
    md = open(src_path, encoding="utf8").read()
    md = FM_RE.sub("", md)
    md = LIQUID_RE.sub(TB_URL, md)
    # 剥 HTML 注释：官方 Jekyll 渲染时注释对读者不可见（全教材仅 certificates.md 一处未定稿），
    # 保留它会让机器翻译的块序错乱（split_blocks 把注释计为一个段落块）
    md = COMMENT_RE.sub("", md)
    # 剥 Jekyll liquid 标签（{% comment %} 等模板注释，官方渲染时不可见，共 12 页受影响）
    md = strip_liquid(md)
    return md.strip() + "\n"


def first_h1(md, fallback):
    m = re.search(r"^#\s+(.+)$", md, re.M)
    return m.group(1).strip() if m else fallback


def official_url(src_rel):
    return TB_URL + "/" + src_rel.replace(".md", ".html")


# ---------------------------------------------------------------- 官方录像（fa26 课表按章节链接连接）

def load_fa26_lectures():
    try:
        return json.load(open(os.path.join(CACHE, "lectures.json"), encoding="utf8"))
    except FileNotFoundError:
        print("警告：lectures.json 缺失（先跑 fetch.py），条目只挂 B 站源")
        return []


def youtube_for(lectures, src_rel):
    """fa26 课表里教材章节链接与本页相同（忽略 # 锚点）的第一讲录像。"""
    target = official_url(src_rel)
    for lec in lectures:
        for ch in lec.get("chapters", []):
            if ch.split("#")[0] == target and lec.get("recording"):
                return lec["recording"], lec["no"], lec["title"]
    return None


# ---------------------------------------------------------------- 练手题（改编自教材 Sanity check 与正文要点；origin: official 的答案取自官方脚注/原文）

PRACTICE = {
    "sec-principles": [
        {"id": "q-sec-econ", "type": "choice", "origin": "official",
         "title": "安全经济学",
         "prompt": "教材说「没有系统对一切攻击都 100% 安全」，部署防御时应遵循什么原则？",
         "options": ["防御的预期收益应与攻击的预期成本相称（1 美元的东西不必配 100 美元的锁）",
                     "一律用最贵最安全的方案", "只防脚本小子，不防有资源的攻击者", "安全是产品的事，与应用开发者无关"],
         "answer": 0,
         "explain": "安全是经济学：防御要花成本，防住的损失应与攻击者花 60 美元撬 1 美元锁的权衡相称（教材 1.1 节）。"},
        {"id": "q-sec-tcb", "type": "choice", "origin": "official",
         "title": "最小权限与可信计算基",
         "prompt": "关于可信计算基（TCB），下列说法哪个是对的？",
         "options": ["TCB 越大越安全，代码越多越可靠", "应把尽可能多的代码移出 TCB，保持 TCB 小而简单",
                     "TCB 只包括硬件，不包括软件", "最小权限原则要求 TCB 拥有全部权限"],
         "answer": 1,
         "explain": "行业平均缺陷率约每千行 1—5 个，TCB 越小缺陷越少；最小权限（least privilege）也要求每个模块只保留必需的权限（教材 1.7 节）。"},
    ],
    "sec-x86": [
        {"id": "q-x86-hex", "type": "text", "origin": "official",
         "title": "二进制转十六进制（官方理解检查）",
         "prompt": "把二进制串 `0b1100000101100001` 转换成十六进制（带 `0x` 前缀）。",
         "answer": ["0xC161"],
         "explain": "每 4 位查一次表：1100→C，0001→1，0110→6，0001→1，得 `0xC161`（教材 2.1 节官方答案）。"},
        {"id": "q-x86-64bit", "type": "text", "origin": "official",
         "title": "64 位地址空间（官方理解检查）",
         "prompt": "64 位系统的地址空间有多少字节？（写成 2 的幂，如 `2^32`）",
         "answer": ["2^64", "2**64", "2 ^ 64"],
         "explain": "地址 64 位，共 $$2^{64}$$ 字节（教材 2.3 节官方答案）。"},
        {"id": "q-x86-regs", "type": "choice", "origin": "official",
         "title": "寄存器指向哪一段内存",
         "prompt": "x86 的 `_eip`、`_ebp`、`_esp` 分别指向 C 内存布局的哪一段？",
         "options": ["都在栈上", "eip 指向代码段（存指令）；ebp 和 esp 指向栈",
                     "eip 在堆上，ebp 和 esp 在静态区", "eip 指向静态区，ebp 和 esp 指向堆"],
         "answer": 1,
         "explain": "eip 是指令指针，指向代码段里的下一条指令；ebp 是帧指针、esp 是栈指针，都指向栈（教材 2.3、2.5 节官方答案）。"},
    ],
    "sec-vulns": [
        {"id": "q-vuln-ra", "type": "choice", "origin": "official",
         "title": "缓冲区溢出的目标",
         "prompt": "栈缓冲区溢出攻击最经典的目标是什么？",
         "options": ["覆盖代码段的指令", "覆盖栈上保存的返回地址，让程序跳到攻击者的代码",
                     "覆盖堆上的全局变量", "把 esp 改成 0"],
         "answer": 1,
         "explain": "调用者的返回地址存在栈帧里、位于局部缓冲区之后，越界写能覆盖它，函数返回时 eip 就跳到攻击者指定的地址（教材 3.6 节）。"},
        {"id": "q-vuln-fmtstr", "type": "choice", "origin": "review",
         "title": "格式化字符串漏洞",
         "prompt": "`printf(user_input)` 为什么危险？",
         "options": ["printf 有内存泄漏 bug", "用户输入里的 %s、%n 会按栈上的随机数据解释，可用于读内存和写内存",
                     "字符串太长会段错误，仅此而已", "只有中文输入才有问题"],
         "answer": 1,
         "explain": "格式化字符串漏洞让攻击者控制格式串：`%x` 泄露栈数据，`%n` 向参数指向的地址写入——直接变成任意写原语（教材 3.10 节）。"},
    ],
    "sec-mitigations": [
        {"id": "q-mit-stack", "type": "choice", "origin": "official",
         "title": "三类缓解措施",
         "prompt": "栈金丝雀（canary）、DEP/NX、ASLR 分别防住攻击的哪一步？",
         "options": ["都能阻止溢出本身发生", "canary 察觉返回地址被改写；DEP 让注入的 shellcode 不可执行；ASLR 让攻击者猜不到代码和栈的地址",
                     "canary 让栈不可执行，DEP 随机化地址，ASLR 察觉溢出", "三者只是名字不同，是一回事"],
         "answer": 1,
         "explain": "现代系统把三种防御叠加使用（纵深防御）：没有任何一层单独能挡住所有攻击，教材 4 章还讲了绕过手段（泄露 canary、ROP、暴力猜地址）。"},
        {"id": "q-mit-rop", "type": "choice", "origin": "official",
         "title": "绕过 DEP",
         "prompt": "DEP 生效（栈不可执行）后，攻击者最经典的绕过手法是什么？",
         "options": ["放弃攻击", "ROP：把返回地址串成一段段已存在代码（如 libc 里的 gadget）拼出想要的逻辑",
                     "把 shellcode 加密", "改用堆溢出就不受 DEP 限制"],
         "answer": 1,
         "explain": "返回导向编程（ROP）不注入新代码，只复用已有代码段里的指令片段；教材 4.7—4.8 节讲了 return-into-libc 与 ROP 链。"},
    ],
    "sec-crypto-intro": [
        {"id": "q-crypto-cia", "type": "choice", "origin": "official",
         "title": "C-I-A 三性",
         "prompt": "密码学里机密性、完整性、认证性之外的第三种基本防御目标「可用性」对应什么攻击？",
         "options": ["窃听", "篡改", "拒绝服务（DoS）", "伪装"],
         "answer": 2,
         "explain": "可用性（availability）被拒绝服务攻击破坏；密码学本身防不了 DoS，需要别的防御（教材 5.1—5.2 节）。"},
    ],
    "sec-symmetric": [
        {"id": "q-sym-otp", "type": "choice", "origin": "official",
         "title": "一次一密",
         "prompt": "一次一密（one-time pad）为什么在实践中几乎不可用？",
         "options": ["它不安全", "密钥和消息等长且只能用一次，安全地分发 n 位密钥的信道本可直接用来传 n 位消息",
                     "加解密太慢", "只能加密英文"],
         "answer": 1,
         "explain": "教材 6 章的原始论证：若有安全信道能传与消息等长的一次性密钥，不如直接用它传消息；这正是引出流密码与分组密码的动机。"},
        {"id": "q-sym-ctr-flip", "type": "choice", "origin": "official",
         "title": "CTR 模式的字节翻转",
         "prompt": "CTR 模式加密后，攻击者把密文第 i 字节翻转，解密出的明文会怎样？",
         "options": ["整块损坏，攻击者无法控制", "恰好第 i 个明文字节被翻转成可控的差值",
                     "解密直接失败报警", "所有后续字节全部错位"],
         "answer": 1,
         "explain": "CTR 是流式异或：C_i = P_i xor KS_i，翻转 C_i 就是翻转 P_i。所以 CTR 必须配合 MAC 认证（教材 6.5 节）。"},
    ],
    "sec-hashes": [
        {"id": "q-hash-props", "type": "choice", "origin": "official",
         "title": "密码学哈希的三个性质",
         "prompt": "密码学哈希函数要求满足哪三条性质？",
         "options": ["压缩、可逆、快速", "抗原像、抗第二原像、抗碰撞",
                     "抗碰撞、加密、签名", "确定性、可逆、雪崩效应"],
         "answer": 1,
         "explain": "抗原像（给 h 找不到 x）、抗第二原像（给 x1 找不到 x2 同哈希）、抗碰撞（找不到任意一对碰撞）；教材 7 章还强调哈希本身没有密钥、不提供认证。"},
    ],
    "sec-macs": [
        {"id": "q-mac-why", "type": "choice", "origin": "official",
         "title": "MAC 防的是什么",
         "prompt": "对称加密已经保证机密性，为什么还需要消息认证码（MAC）？",
         "options": ["MAC 让加密更快", "加密不保证完整性和认证性：攻击者可以翻转密文字节篡改消息，MAC 让收发双方能检测篡改",
                     "MAC 用来交换密钥", "MAC 代替加密即可"],
         "answer": 1,
         "explain": "没有认证的加密面对主动攻击者不安全（教材 8 章：Mallory 篡改、重放、伪造都要靠 MAC 挡）；带认证的加密合称 AEAD。"},
    ],
    "sec-prng": [
        {"id": "q-prng-props", "type": "choice", "origin": "review",
         "title": "伪随机数生成器",
         "prompt": "安全用途的伪随机数生成器（CSPRNG）的核心要求是什么？",
         "options": ["输出必须真随机", "确定性的算法从短种子生成统计上不可预测的输出，且攻击者拿到部分输出推不出后续",
                     "速度必须比密码学哈希快", "种子可以公开"],
         "answer": 1,
         "explain": "PRNG 确定性但不可预测（下一个比特不可预测）；密钥、nonce、canary 都靠它。种子必须来自高熵源（教材 9 章）。"},
    ],
    "sec-pubkey": [
        {"id": "q-rsa-trap", "type": "choice", "origin": "official",
         "title": "陷门函数",
         "prompt": "RSA 依赖的「陷门单向函数」指什么？",
         "options": ["一个方向容易计算，没有额外信息时反方向不可行，但有陷门（私钥）就容易",
                     "两个方向都容易", "两个方向都不可行", "量子计算机算得特别快的函数"],
         "answer": 0,
         "explain": "公钥密码的基石：正方向（加密/验证）人人可算，反方向（解密/伪造）没有私钥不可行（教材 11 章）。"},
    ],
    "sec-signatures": [
        {"id": "q-sig-vs-mac", "type": "choice", "origin": "official",
         "title": "签名与 MAC 的区别",
         "prompt": "数字签名比 MAC 多出来的关键能力是什么？",
         "options": ["更快", "不可抵赖性（non-repudiation）：第三方能验证签名者身份，MAC 只有共享密钥的双方能验",
                     "签名不用哈希", "签名只能用于文件"],
         "answer": 1,
         "explain": "MAC 的验证能力随密钥共享扩散，任何持有密钥的人都能伪造，无法向第三方证明来源；签名用私钥签、公钥验（教材 12 章）。"},
    ],
    "sec-certificates": [
        {"id": "q-cert-ca", "type": "choice", "origin": "official",
         "title": "证书解决什么问题",
         "prompt": "TLS 里证书（certificate）与证书颁发机构（CA）解决的核心问题是什么？",
         "options": ["加密数据", "把公钥和域名绑定，并给这个绑定做签名背书，防止中间人替换公钥",
                     "压缩传输内容", "防止 DoS"],
         "answer": 1,
         "explain": "没有证书，攻击者可在 Diffie-Hellman 时插入自己的公钥做中间人；CA 的签名链让浏览器能验证「这个公钥确实属于该网站」（教材 13 章）。"},
    ],
    "sec-passwords": [
        {"id": "q-pw-salt", "type": "choice", "origin": "official",
         "title": "口令存储",
         "prompt": "服务器存用户口令的正确做法是什么？",
         "options": ["明文存数据库方便找回", "用慢哈希（bcrypt 等）加盐后存哈希值",
                     "可逆加密存口令", "MD5 哈希就足够"],
         "answer": 1,
         "explain": "加盐挡住彩虹表预计算，慢哈希让离线暴力破解每个口令都代价高昂（教材 14 章）。"},
    ],
    "sec-sqli": [
        {"id": "q-sqli-def", "type": "choice", "origin": "official",
         "title": "SQL 注入的防法",
         "prompt": "防御 SQL 注入的根本手段是什么？",
         "options": ["过滤单引号", "参数化查询（prepared statement）：代码与数据彻底分离",
                     "数据库改名", "把 SQL 拼接隐藏在前端"],
         "answer": 1,
         "explain": "任何基于黑名单过滤的方案都能被绕过；参数化查询让用户输入永远只当数据、不当 SQL 代码解释（教材 17 章）。"},
    ],
    "sec-xss": [
        {"id": "q-xss-def", "type": "choice", "origin": "official",
         "title": "XSS 的防法",
         "prompt": "防御 XSS 的根本原则是什么？",
         "options": ["禁止用户输入任何字符", "输出编码（escaping）：把不可信数据放进 HTML 前按上下文转义",
                     "只用 POST 不用 GET", "把输入长度限制到 10"],
         "answer": 1,
         "explain": "XSS 是「不可信数据被浏览器当代码执行」；按输出上下文（HTML 体、属性、JS、URL）转义是根本，CSP 是第二层（教材 22 章）。"},
    ],
    "sec-csrf": [
        {"id": "q-csrf-def", "type": "choice", "origin": "official",
         "title": "CSRF 的原理",
         "prompt": "CSRF 攻击能成立的前提是什么？",
         "options": ["服务器被入侵", "浏览器会自动带上 Cookie：受害者已登录的网站上，恶意页面能让请求自动携带受害者凭证发出",
                     "密码太弱", "网络被窃听"],
         "answer": 1,
         "explain": "防法包括 CSRF token（攻击者跨站拿不到）、SameSite Cookie；教材 21 章从「浏览器自动附带凭证」讲起。"},
    ],
    "sec-net-intro": [
        {"id": "q-net-adv", "type": "choice", "origin": "official",
         "title": "攻击者模型",
         "prompt": "按教材分类，「能观察但一般不能修改」网络流量的攻击者叫什么？",
         "options": ["off-path（离路）", "on-path（在路上）", "man-in-the-middle（中间人）", "insider（内部人员）"],
         "answer": 1,
         "explain": "off-path 连流量都看不到；on-path 能看到并可注入/篡改（如 ARP 欺骗后升级为 MITM）；MITM 能完整重写双向流量（教材 25 章）。"},
    ],
    "sec-arp": [
        {"id": "q-arp-mitm", "type": "choice", "origin": "official",
         "title": "ARP 欺骗的效果（官方理解检查）",
         "prompt": "Mallory 对同一局域网内的受害者发起 ARP 欺骗后，她成为哪类攻击者？",
         "options": ["off-path", "on-path", "中间人（man-in-the-middle）：可收发双方消息、篡改后再转发", "她拿不到任何流量"],
         "answer": 2,
         "explain": "教材官方答案：ARP 欺骗让 Mallory 冒充网关与受害者通信，升级为 MITM。"},
    ],
    "sec-bgp": [
        {"id": "q-bgp-count", "type": "text", "origin": "official",
         "title": "子网大小（官方理解检查）",
         "prompt": "`128.32.131/24` 子网里有多少个地址？（写成 2 的幂，如 `2^8`）",
         "answer": ["2^8", "2**8", "256", "2 ^ 8"],
         "explain": "教材官方答案：前缀 24 位，剩 32−24=8 位主机部分，共 $$2^8$$ 个地址。"},
    ],
    "sec-dhcp": [
        {"id": "q-dhcp-bcast", "type": "choice", "origin": "official",
         "title": "DHCP discover 为什么广播（官方理解检查）",
         "prompt": "DHCP 的 client discover 报文为什么必须广播发出？",
         "options": ["广播省带宽", "客户端此时根本不知道服务器在哪里（甚至还没有 IP）",
                     "协议规定的仪式，没有理由", "单播会被防火墙拦"],
         "answer": 1,
         "explain": "教材官方答案：DHCP 之前客户端不知道服务器位置，也没有 IP，只能广播找服务器。"},
    ],
    "sec-dns": [
        {"id": "q-dns-sport", "type": "choice", "origin": "official",
         "title": "源端口随机化（官方理解检查）",
         "prompt": "DNS 查询把源端口随机化，对「在路上」的攻击者额外增加了多少安全？",
         "options": ["大幅增加：要猜 16 位端口", "没有任何增加：在路上攻击者看得见源端口",
                     "把查询加密了", "防住了离路攻击者的缓存投毒"],
         "answer": 1,
         "explain": "教材官方答案：源端口随机化只增加离路攻击者的猜测空间（对在路上攻击者无增益）。"},
    ],
    "sec-dnssec": [
        {"id": "q-dnssec-conf", "type": "choice", "origin": "official",
         "title": "DNSSEC 不提供什么（官方理解检查）",
         "prompt": "DNSSEC 为什么不关心机密性？",
         "options": ["疏忽，后来补上了", "DNS 响应不含敏感数据，任何人本来就能查询；DNSSEC 只补完整性与认证性",
                     "机密性太贵", "机密性会破坏 DNS 缓存"],
         "answer": 1,
         "explain": "教材官方答案：DNS 数据公开可查，DNSSEC 用数字签名补上完整性与认证性，不做加密。"},
    ],
    "sec-tls": [
        {"id": "q-tls-what", "type": "choice", "origin": "review",
         "title": "TLS 靠什么防中间人",
         "prompt": "TLS 握手中防中间人替换公钥的关键机制是什么？",
         "options": ["对称加密", "证书：服务器公钥由 CA 签名背书，浏览器内置的根证书可验证",
                     "IP 白名单", "HTTP 头里的口令"],
         "answer": 1,
         "explain": "Diffie-Hellman 本身不认证对端；证书把公钥与域名绑定并由 CA 链签名，浏览器用预置根证书验证（教材 31 章）。"},
    ],
    "sec-dos": [
        {"id": "q-dos-amp", "type": "choice", "origin": "official",
         "title": "放大攻击",
         "prompt": "DoS 放大攻击（amplification）为什么用 UDP 协议（如 DNS）效果好？",
         "options": ["UDP 更快", "UDP 无握手、源地址可伪造：小请求伪装成受害者 IP 发出，长响应涌向受害者",
                     "UDP 加密了", "DNS 响应必须很大"],
         "answer": 1,
         "explain": "IP 源地址伪造 + 请求小响应大 = 放大；教材 34 章用 DNS/NTP 放大举例，防御靠入口过滤（BCP 38）。"},
    ],
    "sec-malware": [
        {"id": "q-mal-worm", "type": "choice", "origin": "official",
         "title": "病毒与蠕虫",
         "prompt": "病毒（virus）和蠕虫（worm）的关键区别是什么？",
         "options": ["病毒更危险", "蠕虫能自主传播，病毒需要宿主文件/用户动作帮助传播",
                     "蠕虫只感染 Linux", "没有区别"],
         "answer": 1,
         "explain": "教材 38 章：蠕虫无需人类动作即可利用漏洞自我复制（如 Morris worm、WannaCry 借 SMB 漏洞）。"},
    ],
}


# ---------------------------------------------------------------- course.json

def build_course(pages_meta, lectures):
    old_path = os.path.join(OUT, "course.json")
    old = json.load(open(old_path, encoding="utf8")) if os.path.exists(old_path) else {}
    old_ids = {it["id"] for m in old.get("modules", []) for it in m.get("items", [])}

    modules = []
    modules.append({
        "id": "start", "title": "开始之前",
        "items": [{
            "id": "guide", "kind": "reading", "title": "学习指南：怎样走完这门课", "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南：怎样走完这门课"}],
            "videos": [],
            "links": [
                {"kind": "textbook", "label": "官方教材（英文）", "url": TB_URL + "/"},
                {"kind": "website", "label": "课程网站（2026 秋）", "url": "https://fa26.cs161.org/"},
                {"kind": "repo", "label": "教材源仓库", "url": "https://github.com/cs161-staff/textbook"},
            ],
            "practice": [],
        }],
    })

    def videos_for(entry):
        out = []
        p = entry.get("bili")
        if p:
            out.append({"kind": "video",
                        "label": "讲座录像 · CS161 2023 秋（B 站，中英字幕，27 讲全集）",
                        "url": BILI + str(p)})
        yt = youtube_for(lectures, entry["src"]) if lectures else None
        if yt:
            url, no, title = yt
            out.append({"kind": "video",
                        "label": "官方录像 · CS161 2026 秋 第 %d 讲（YouTube）" % no,
                        "url": url})
        return out

    for mod_id, mod_title, entries in MODULES[1:]:
        items = []
        for entry in entries:
            item_id, zh_title, src, bili = entry[0], entry[1], entry[2], entry[3] if len(entry) > 3 else None
            optional = bool(entry[4]) if len(entry) > 4 else False
            meta = pages_meta[item_id]
            item = {
                "id": item_id, "kind": "lecture", "title": zh_title,
                "periods": PERIODS.get(item_id, 3),
                **({"optional": True} if optional else {}),
                "pages": [{"id": item_id, "title": zh_title}],
                "videos": videos_for({"src": src, "bili": bili}),
                "links": [
                    {"kind": "textbook", "label": "教材原文（英文）", "url": official_url(src)},
                    {"kind": "slides", "label": "官方幻灯片（按讲）", "url": "https://cs161.org/"},
                ],
                "practice": PRACTICE.get(item_id, []),
            }
            items.append(item)
        modules.append({"id": mod_id, "title": mod_title, "items": items})

    # 实验挂在对应单元
    def find_module(mid):
        return next(m for m in modules if m["id"] == mid)

    for mid, item_id, title, periods in [
        ("memory", "lab1-memory", "实验 1：内存安全编程（C）", 4),
        ("crypto", "lab2-crypto", "实验 2：现代密码学编程（Python）", 4),
        ("web", "lab3-web", "实验 3：Web 与协议安全编程（Python）", 3),
    ]:
        find_module(mid)["items"].append({
            "id": item_id, "kind": "lab", "title": title, "periods": periods,
            "pages": [{"id": item_id, "title": title}],
            "videos": [], "links": [], "practice": [],
        })

    # 附录：术语表
    g = GLOSSARY
    find_module("appendix")["items"].append({
        "id": g[0], "kind": "reading", "title": g[1], "periods": PERIODS.get(g[0], 1),
        "optional": True,
        "pages": [{"id": g[0], "title": g[1]}],
        "videos": [], "links": [{"kind": "textbook", "label": "教材原文（英文）", "url": official_url(g[2])}],
        "practice": [],
    })

    # 结课考核
    find_module("final")["items"].append({
        "id": "exam-final", "kind": "exam", "title": "结课限时考核（改编自官方真题）", "periods": 3,
        "pages": [{"id": "exam-final", "title": "考核说明"}],
        "videos": [],
        "links": [
            {"kind": "exams", "label": "官方考试复习工作纸（fa26）", "url": "https://fa26.cs161.org/"},
            {"kind": "textbook", "label": "官方教材", "url": TB_URL + "/"},
        ],
        "practice": [],
    })

    course = {
        "format": "hiana-course@1",
        "slug": "cs161",
        "title": "UCB CS161：计算机安全（Computer Security）",
        "category": old.get("category", "计算机系统安全"),
        "provider": "UC Berkeley",
        "instructors": ["David Wagner", "Nicholas Weaver", "Peyrin Kao"],
        "language": old.get("language", "C, Go"),
        "prerequisites": old.get("prerequisites", "CS61A, CS61B, CS61C"),
        "difficulty": old.get("difficulty", 5),
        "hours": old.get("hours", "150 小时"),
        "summary": "伯克利计算机安全课程：安全原则、内存安全（x86 栈布局、缓冲区溢出与缓解）、现代密码学（对称/公钥、哈希、MAC、签名与 PKI）、Web 安全（SQL 注入、XSS、CSRF、同源策略）、网络安全（TCP/IP、DNS/BGP、TLS、防火墙与 DoS）五大单元。",
        "tags": old.get("tags", []),
        "license": (
            "介绍文字 © csdiy.wiki，MIT 许可；讲义为官方教材原文（textbook.cs161.org，"
            "David Wagner 等，CC BY-SA 4.0），中文翻译 海纳协会（非官方机器翻译，仅供本校学习）；"
            "视频：B 站中英字幕转载与官方 YouTube 录像"
        ),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "textbook", "label": "官方教材", "url": TB_URL + "/"},
            {"kind": "website", "label": "课程网站（2026 秋）", "url": "https://fa26.cs161.org/"},
            {"kind": "repo", "label": "教材源仓库", "url": "https://github.com/cs161-staff/textbook"},
        ],
        "modules": modules,
    }
    return course, old_ids


# ---------------------------------------------------------------- 主流程

def main():
    check_only = "--check" in sys.argv
    if not os.path.isdir(SRC):
        raise SystemExit("教材源缺失：%s（先跑 fetch.py）" % SRC)
    lectures = load_fa26_lectures()

    pages_meta = {}
    for mod_id, _mod_title, entries in MODULES[1:]:
        for entry in entries:
            item_id = entry[0]
            src = entry[2]
            body = page_body(os.path.join(SRC, src))
            pages_meta[item_id] = {"body": body, "src": src, "en_title": first_h1(body, item_id)}
    g = GLOSSARY
    pages_meta[g[0]] = {"body": page_body(os.path.join(SRC, g[2])), "src": g[2],
                        "en_title": first_h1(page_body(os.path.join(SRC, g[2])), g[0])}

    course, old_ids = build_course(pages_meta, lectures)

    if check_only:
        n_items = sum(len(m["items"]) for m in course["modules"])
        n_pr = sum(len(it.get("practice", [])) for m in course["modules"] for it in m["items"])
        print("对账：%d 模块 / %d 条目 / 练手题 %d 道" % (len(course["modules"]), n_items, n_pr))
        return

    os.makedirs(OUT, exist_ok=True)
    shutil.copy(os.path.join(OUT, "course.json"), "/tmp/cs161-course-backup.json")

    # 英文原文写 .en.md；中文 .md 归 translate.py 管，绝不覆盖
    for item_id, meta in pages_meta.items():
        with open(os.path.join(OUT, item_id + ".en.md"), "w", encoding="utf8") as f:
            f.write(EN_DISCLAIMER + "\n" + meta["body"])

    # 学习指南 + 考核说明 + 实验说明（人工双语）
    for name in ("guide.md", "guide.en.md", "exam-final.md", "exam-final.en.md",
                 "lab1-memory.md", "lab1-memory.en.md",
                 "lab2-crypto.md", "lab2-crypto.en.md",
                 "lab3-web.md", "lab3-web.en.md"):
        src = os.path.join(HERE, name)
        if not os.path.exists(src):
            raise SystemExit("缺源文件：%s" % src)
        shutil.copy(src, os.path.join(OUT, name))

    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)

    n_items = sum(len(m["items"]) for m in course["modules"])
    n_pr = sum(len(it.get("practice", [])) for m in course["modules"] for it in m["items"])
    n_videos = sum(len(it.get("videos", [])) for m in course["modules"] for it in m["items"])
    print("cs161 重建完成：%d 模块 / %d 条目 / %d 页英文原文（中文由 translate.py 生成）/ 练手题 %d 道 / 视频源 %d 个"
          % (len(course["modules"]), n_items, len(pages_meta), n_pr, n_videos))
    dropped = old_ids - {it["id"] for m in course["modules"] for it in m["items"]}
    if dropped:
        print("警告：旧条目被删除：%s" % sorted(dropped))


if __name__ == "__main__":
    main()
