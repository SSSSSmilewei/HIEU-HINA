#!/usr/bin/env python3
"""HIANA 预备接管：切换 study.hina.club 的 A 记录。

用法：
  python3 takeover.py --show                # 只看当前解析记录
  python3 takeover.py --ip 1.2.3.4        # 把 A 记录切到指定 IP（接管）
  python3 takeover.py --ip 10.30.1.2      # 切回学校服务器（归还）

钥匙（先造好）：
  ~/.config/hiana-standby/aliyun.env 两行：
    ALIYUN_ACCESSKEY_ID=LTAI...
    ALIYUN_ACCESSKEY_SECRET=...
  RAM 子账号只给 AliyunDNSFullAccess，泄露也只动得了 DNS。

注意：
  - 本脚本尚未拿真实 AccessKey 联调过，首次使用先 --show 验证签名和记录。
  - IP 必须显式给。本机开着 Clash，自动探测公网 IP 会拿到代理出口，
    写错记录比不切更糟；给内网 IP（如 10.30.x）则只有校园网内有效。
  - TTL 固定 600（阿里云免费版最低值），切换后最长 10 分钟全网生效。
"""
import argparse
import base64
import hashlib
import hmac
import ipaddress
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

ENV_FILE = os.path.expanduser("~/.config/hiana-standby/aliyun.env")
API = "https://dns.aliyuncs.com/"
DEFAULT_DOMAIN = "hina.club"
DEFAULT_RR = "study"
TTL = 600


def load_keys():
    if not os.path.exists(ENV_FILE):
        sys.exit(
            "未找到 %s\n"
            "先在阿里云控制台建 RAM 子账号（权限只给 AliyunDNSFullAccess），\n"
            "生成 AccessKey 后把两行写进上面这个文件，chmod 600。" % ENV_FILE
        )
    kv = {}
    for line in open(ENV_FILE, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            kv[k.strip()] = v.strip().strip('"').strip("'")
    if "ALIYUN_ACCESSKEY_ID" not in kv or "ALIYUN_ACCESSKEY_SECRET" not in kv:
        sys.exit("钥匙文件里缺 ALIYUN_ACCESSKEY_ID / ALIYUN_ACCESSKEY_SECRET")
    return kv["ALIYUN_ACCESSKEY_ID"], kv["ALIYUN_ACCESSKEY_SECRET"]


def call(action, params, ak, sk):
    q = {
        "Format": "JSON",
        "Version": "2015-01-09",
        "AccessKeyId": ak,
        "SignatureMethod": "HMAC-SHA1",
        "SignatureVersion": "1.0",
        "SignatureNonce": uuid.uuid4().hex,
        "Timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "Action": action,
    }
    q.update(params)

    def enc(s):
        return urllib.parse.quote(str(s), safe="-_.~")

    query = "&".join("%s=%s" % (enc(k), enc(v)) for k, v in sorted(q.items()))
    sts = "GET&%2F&" + enc(query)
    sig = base64.b64encode(
        hmac.new((sk + "&").encode(), sts.encode(), hashlib.sha1).digest()
    ).decode()
    url = API + "?Signature=" + enc(sig) + "&" + query
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            err = json.loads(body)
            sys.exit("阿里云 API 出错 %s: %s %s" % (e.code, err.get("Code"), err.get("Message")))
        except json.JSONDecodeError:
            sys.exit("阿里云 API 出错 %s: %s" % (e.code, body[:300]))


def get_records(ak, sk, domain, rr):
    data = call("DescribeSubDomainRecords",
                {"SubDomain": rr + "." + domain, "Type": "A"}, ak, sk)
    return data.get("DomainRecords", {}).get("Record", [])


def main():
    ap = argparse.ArgumentParser(description="HIANA 预备接管：切换 study.hina.club 的 A 记录")
    ap.add_argument("--domain", default=DEFAULT_DOMAIN)
    ap.add_argument("--rr", default=DEFAULT_RR)
    ap.add_argument("--show", action="store_true", help="只看当前解析记录，不修改")
    ap.add_argument("--ip", help="要切换到的目标 IPv4 地址（不给或带 --show 时只看记录）")
    args = ap.parse_args()

    if args.ip is not None:
        try:
            ipaddress.IPv4Address(args.ip)
        except ipaddress.AddressValueError:
            sys.exit("无效的 IPv4 地址：%s" % args.ip)

    ak, sk = load_keys()
    records = get_records(ak, sk, args.domain, args.rr)

    if not records:
        print("%s.%s 还没有 A 记录" % (args.rr, args.domain))
    else:
        for r in records:
            print("%s.%s -> %s  (RecordId=%s, TTL=%s)" % (args.rr, args.domain, r["Value"], r["RecordId"], r.get("TTL")))
    if args.show or args.ip is None:
        return

    if len(records) > 1:
        sys.exit("检测到 %d 条 A 记录，请先在阿里云控制台清理多余记录再切换，避免 DNS 分裂" % len(records))

    if records and records[0]["Value"] == args.ip:
        print("已经是 %s，不用动" % args.ip)
        return

    if records:
        old = records[0]["Value"]
        call("UpdateDomainRecord",
             {"RecordId": records[0]["RecordId"], "RR": args.rr, "Type": "A", "Value": args.ip, "TTL": TTL},
             ak, sk)
        print("已更新 %s.%s: %s -> %s" % (args.rr, args.domain, old, args.ip))
        print("切回时用 --ip %s" % old)
    else:
        call("AddDomainRecord",
             {"DomainName": args.domain, "RR": args.rr, "Type": "A", "Value": args.ip, "TTL": TTL},
             ak, sk)
        print("已新建 %s.%s -> %s" % (args.rr, args.domain, args.ip))
    print("生效时间最长 %d 秒" % TTL)


if __name__ == "__main__":
    main()
