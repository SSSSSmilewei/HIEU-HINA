#!/bin/bash
# HIANA judge harness for 15445 proj2 (B+ Tree)
set -u
cd /w
echo "Compiling bplus_tree.cc + bplus_tree_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o test_bin \
     bplus_tree.cc bplus_tree_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./test_bin
