#!/bin/bash
# HIANA judge harness for CS144 lab5 (Router LPM)
set -u
cd /w
echo "Compiling router.cc + router_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o test_bin \
     router.cc router_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./test_bin
