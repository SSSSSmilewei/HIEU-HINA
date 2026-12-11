#!/bin/bash
# HIANA judge harness for 15445 proj1 (LRU-K Replacer)
set -u
cd /w
echo "Compiling lru_k_replacer.cc + lru_k_replacer_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o test_bin \
     lru_k_replacer.cc lru_k_replacer_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./test_bin
