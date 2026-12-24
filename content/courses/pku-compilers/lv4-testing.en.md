> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv4.3. Testing

This chapter involves relatively more content, and is also harder to understand than the previous chapters. It is not easy for you to get this far—I give you a ~big sow~ thumbs up! ( ´∀`)b

At present, your compiler can already handle constants and variables, and the programs it can handle already look quite decent—very good!

Before completing this chapter, let's run some tests first.

## Local testing

Test Koopa IR:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -koopa -s lv4 /root/compiler
```

Test RISC-V assembly:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -riscv -s lv4 /root/compiler
```

## Online Judge

PKU's internal OJ is restricted to enrolled students; for self-study on this site, run the `autotest` command above in the local Docker environment and complete the matching on-site OJ assignments and final quiz.
