# 判题沙箱：开源 go-judge（https://github.com/criyle/go-judge）加各语言的编译器和解释器。
# 运行时要 --privileged（go-judge 用 Linux 命名空间和 cgroup 隔离每次运行），只监听本机或内网。
FROM criyle/go-judge:latest AS gojudge

FROM node:20-bookworm
# 国内装包慢，换清华镜像；Python 3.11、gcc、g++ 基础镜像已经自带
# 判题语言全家桶（故事 10.5，负责人 2026-12-06「什么奇奇怪怪的都可以加上」）：
# Rust、Go、TypeScript(deno)、Lua、Ruby、PHP、Pascal、Fortran、Haskell、NASM 汇编、OCaml；bash/perl 基础镜像自带
RUN sed -i 's|deb.debian.org|mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list.d/debian.sources \
 && apt-get update \
 && apt-get install -y --no-install-recommends openjdk-17-jdk-headless sqlite3 \
      rustc cargo golang lua5.4 ruby php-cli fpc gfortran nasm ghc ocaml \
 && rm -rf /var/lib/apt/lists/*
# deno（TypeScript 直跑）：单二进制装到 /usr/local/bin（mount.yaml 已同步加挂载）
RUN curl -fsSL https://github.com/denoland/deno/releases/latest/download/deno-x86_64-unknown-linux-gnu.zip -o /tmp/deno.zip \
 && apt-get update && apt-get install -y --no-install-recommends unzip && unzip -o /tmp/deno.zip -d /usr/local/bin && rm /tmp/deno.zip \
 && apt-get purge -y unzip && rm -rf /var/lib/apt/lists/*
COPY --from=gojudge /opt/go-judge /opt/go-judge
# 沙箱里能看到的目录：在 go-judge 自带的配置上把 Java 21 换成 Debian 12 的 Java 17
COPY mount.yaml /opt/mount.yaml
WORKDIR /opt
EXPOSE 5050
ENTRYPOINT ["/opt/go-judge", "-http-addr", ":5050"]
