> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv9.4. Testing

“Click!”

You pressed `Ctrl + S` (or perhaps `Cmd + S` or `:w` or `C-x C-s`), with a clean and decisive motion, as if a samurai were sheathing his sword. The Charizard that once seemed to you forever undefeatable is now barely alive.

With scorched earth beneath your feet, the light of dawn before your eyes, and a flood of mixed emotions in your heart.

At this point, your compiler can already handle all valid SysY programs! Congratulations, you are the best!

Before completing this chapter, let's run some tests first.

## Local Testing

### Testing Only This Chapter

Test Koopa IR:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -koopa -s lv9 /root/compiler
```

Test RISC-V assembly:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -riscv -s lv9 /root/compiler
```

### Test all chapters

Test Koopa IR:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -koopa /root/compiler
```

Test RISC-V assembly:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -riscv /root/compiler
```

## Online Judge

PKU's internal OJ is restricted to enrolled students; for self-study on this site, run the `autotest` command above in the local Docker environment and complete the matching on-site OJ assignments and final quiz.
