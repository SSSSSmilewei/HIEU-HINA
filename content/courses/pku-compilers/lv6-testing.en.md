> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv6.3. Testing

Your compiler can now handle `if/else` statements; the programs it can handle have become much more complex, and it no longer looks like a simple calculator — things are getting interesting!

Before finishing this chapter, let's do some testing.

## Local testing

Test Koopa IR:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -koopa -s lv6 /root/compiler
```

Test RISC-V assembly:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -riscv -s lv6 /root/compiler
```

## Online Judge

PKU's internal OJ is restricted to enrolled students; for self-study on this site, run the `autotest` command above in the local Docker environment and complete the matching on-site OJ assignments and final quiz.
