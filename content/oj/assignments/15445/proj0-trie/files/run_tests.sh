#!/bin/bash
# HIANA judge harness for 15445 proj0 (COW Trie)
set -u
cd /w
echo "Compiling trie.cc + trie_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o test_bin \
     trie.cc trie_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./test_bin
